# Reference Implementations — Hardened Clean Architecture

Implementações completas de referência movidas de [`../SKILL.md`](../SKILL.md) para leitura sob demanda.

## 1. `Result<T, E>` e `Option<T>` de Zero Alocação (`src/core/types/result.ts`)

```typescript
export type Result<T, E> =
  | { readonly ok: true; readonly value: T; readonly error?: never }
  | { readonly ok: false; readonly error: E; readonly value?: never };

export type Option<T> =
  | { readonly isSome: true; readonly value: T }
  | { readonly isSome: false; readonly value?: never };

export const NONE: Option<never> = Object.freeze({ isSome: false });
export const Ok = <T>(value: T): Result<T, never> => ({ ok: true, value });
export const Err = <E>(error: E): Result<never, E> => ({ ok: false, error });
export const Some = <T>(value: T): Option<T> => ({ isSome: true, value });
export const None = <T = never>(): Option<T> => NONE;

export function assertNever(x: never): never {
  throw new Error(`Exaustividade violada! Valor inesperado: ${JSON.stringify(x)}`);
}
```

## 2. `DeterministicAtomicSwap` (`src/core/concurrency/DeterministicAtomicSwap.ts`)

```typescript
import * as fs from 'fs';
import * as path from 'path';
import * as crypto from 'crypto';
import { Result, Ok, Err } from '../types/result';

export interface AtomicWriteReceipt {
  readonly targetPath: string;
  readonly byteLength: number;
  readonly sha256: string;
  readonly committedAt: number;
}

export type AtomicSwapError =
  | { code: 'PRE_SWAP_HASH_MISMATCH'; expectedHash: string; actualHash: string }
  | { code: 'POST_SWAP_VERIFICATION_FAILED'; expectedHash: string; readHash: string }
  | { code: 'FS_RENAME_FAILED'; originalError: Error }
  | { code: 'FS_STAGING_ERROR'; originalError: Error };

export class DeterministicAtomicSwap {
  public static writeAtomicVerified(
    targetPath: string,
    content: string | Buffer
  ): Result<AtomicWriteReceipt, AtomicSwapError> {
    const dir = path.dirname(targetPath);
    if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });

    const payloadBuffer = Buffer.isBuffer(content) ? content : Buffer.from(content, 'utf-8');
    const expectedSha256 = crypto.createHash('sha256').update(payloadBuffer).digest('hex');
    const tempSuffix = `${process.pid}.${Date.now()}.${crypto.randomBytes(4).toString('hex')}`;
    const tempPath = `${targetPath}.tmp.${tempSuffix}`;

    try {
      const fd = fs.openSync(tempPath, 'w', 0o666);
      try {
        fs.writeFileSync(fd, payloadBuffer);
        fs.fsyncSync(fd);
      } finally {
        fs.closeSync(fd);
      }

      const stagedHash = crypto.createHash('sha256').update(fs.readFileSync(tempPath)).digest('hex');
      if (stagedHash !== expectedSha256) {
        try { fs.unlinkSync(tempPath); } catch {}
        return Err({ code: 'PRE_SWAP_HASH_MISMATCH', expectedHash: expectedSha256, actualHash: stagedHash });
      }

      try {
        fs.renameSync(tempPath, targetPath);
      } catch (renameErr: unknown) {
        try { fs.unlinkSync(tempPath); } catch {}
        return Err({ code: 'FS_RENAME_FAILED', originalError: renameErr instanceof Error ? renameErr : new Error(String(renameErr)) });
      }

      const postSwapHash = crypto.createHash('sha256').update(fs.readFileSync(targetPath)).digest('hex');
      if (postSwapHash !== expectedSha256) {
        return Err({ code: 'POST_SWAP_VERIFICATION_FAILED', expectedHash: expectedSha256, readHash: postSwapHash });
      }

      return Ok({ targetPath, byteLength: payloadBuffer.length, sha256: postSwapHash, committedAt: Date.now() });
    } catch (stagingErr: unknown) {
      try { if (fs.existsSync(tempPath)) fs.unlinkSync(tempPath); } catch {}
      return Err({ code: 'FS_STAGING_ERROR', originalError: stagingErr instanceof Error ? stagingErr : new Error(String(stagingErr)) });
    }
  }
}
```

## 3. `FsLockEngine` (`src/core/concurrency/FsLockEngine.ts`)

```typescript
import * as fs from 'fs';
import * as crypto from 'crypto';
import { Result, Ok, Err } from '../types/result';

export interface LockMetadata {
  lockVersion: string;
  resourcePath: string;
  acquiredAt: number;
  ttlMs: number;
  ownerSubagentId: string;
  ownerPid: number;
  leaseSignature: string;
}

export type LockAcquisitionError =
  | { code: 'RESOURCE_LOCKED'; resource: string; holderPid: number; remainingTtlMs: number }
  | { code: 'STALE_LOCK_RECOVERY_FAILED'; cause: string }
  | { code: 'IO_SYSTEM_ERROR'; message: string };

export class FsLockEngine {
  private static readonly LOCK_EXTENSION = '.lock';
  private static readonly DEFAULT_TTL_MS = 15000;

  public static acquireLock(
    targetFilePath: string,
    ownerSubagentId: string,
    ttlMs: number = this.DEFAULT_TTL_MS
  ): Result<{ lockPath: string; release: () => void }, LockAcquisitionError> {
    const lockPath = `${targetFilePath}${this.LOCK_EXTENSION}`;
    const now = Date.now();
    const leaseSignature = crypto.randomBytes(16).toString('hex');
    const payload = JSON.stringify({
      lockVersion: '6.0.0', resourcePath: targetFilePath, acquiredAt: now, ttlMs,
      ownerSubagentId, ownerPid: process.pid, leaseSignature,
    } satisfies LockMetadata, null, 2);

    const writeWx = () => {
      const fd = fs.openSync(lockPath, 'wx');
      try { fs.writeFileSync(fd, payload, 'utf-8'); fs.fsyncSync(fd); } finally { fs.closeSync(fd); }
      return Ok({ lockPath, release: () => this.releaseLock(lockPath, leaseSignature) });
    };

    try {
      return writeWx();
    } catch (error: unknown) {
      if ((error as NodeJS.ErrnoException)?.code === 'EEXIST') {
        const staleEval = this.evaluateAndRecoverStaleLock(lockPath, now);
        if (!staleEval.ok) return Err(staleEval.error);
        try { return writeWx(); } catch {
          return Err({ code: 'RESOURCE_LOCKED', resource: targetFilePath, holderPid: -1, remainingTtlMs: ttlMs });
        }
      }
      return Err({ code: 'IO_SYSTEM_ERROR', message: error instanceof Error ? error.message : String(error) });
    }
  }

  private static evaluateAndRecoverStaleLock(lockPath: string, now: number): Result<void, LockAcquisitionError> {
    try {
      if (!fs.existsSync(lockPath)) return Ok(undefined);
      const meta: LockMetadata = JSON.parse(fs.readFileSync(lockPath, 'utf-8'));
      if (now - meta.acquiredAt > meta.ttlMs || !this.isProcessAlive(meta.ownerPid)) {
        fs.unlinkSync(lockPath);
        return Ok(undefined);
      }
      return Err({ code: 'RESOURCE_LOCKED', resource: meta.resourcePath, holderPid: meta.ownerPid, remainingTtlMs: Math.max(0, meta.ttlMs - (now - meta.acquiredAt)) });
    } catch (e: unknown) {
      return Err({ code: 'STALE_LOCK_RECOVERY_FAILED', cause: e instanceof Error ? e.message : String(e) });
    }
  }

  public static releaseLock(lockPath: string, leaseSignature: string): void {
    try {
      if (!fs.existsSync(lockPath)) return;
      const meta: LockMetadata = JSON.parse(fs.readFileSync(lockPath, 'utf-8'));
      if (meta.leaseSignature === leaseSignature) fs.unlinkSync(lockPath);
    } catch {}
  }

  private static isProcessAlive(pid: number): boolean {
    try { process.kill(pid, 0); return true; } catch (e: unknown) { return (e as NodeJS.ErrnoException)?.code === 'EPERM'; }
  }

  public static calculateJitterDelay(attempt: number, baseMs = 50, maxMs = 2500): number {
    return Math.floor(Math.random() * Math.min(maxMs, baseMs * Math.pow(2, attempt)));
  }
}
```

## 4. Polling Resiliente com Jitter (`src/lib/resilientPolling.ts`)

```typescript
import { Result, Ok, Err } from '../core/types/result';

export interface BackoffOptions {
  initialDelayMs: number;
  maxDelayMs: number;
  maxAttempts: number;
  backoffFactor: number;
}

export type PollingError =
  | { code: 'POLLING_TIMEOUT'; attempts: number }
  | { code: 'CHECK_FAILED'; cause: Error };

export async function pollUntilReady<T>(
  checkFn: () => Promise<T | null>,
  options: BackoffOptions = { initialDelayMs: 200, maxDelayMs: 5000, maxAttempts: 10, backoffFactor: 1.5 }
): Promise<Result<T, PollingError>> {
  let attempt = 0;
  let delay = options.initialDelayMs;
  while (attempt < options.maxAttempts) {
    try {
      const result = await checkFn();
      if (result !== null) return Ok(result);
    } catch (err: unknown) {
      return Err({ code: 'CHECK_FAILED', cause: err instanceof Error ? err : new Error(String(err)) });
    }
    attempt++;
    if (attempt >= options.maxAttempts) break;
    await new Promise((r) => setTimeout(r, delay * (0.85 + Math.random() * 0.3)));
    delay = Math.min(delay * options.backoffFactor, options.maxDelayMs);
  }
  return Err({ code: 'POLLING_TIMEOUT', attempts: options.maxAttempts });
}
```

## 5. Exemplo Contrastivo de Serviço (`UserService`)

- **Errado:** `// TODO`, concatenação SQL, `catch (e) { return null; }`, acoplamento direto ao global `db`.
- **Correto:** porta `UserRepository` injetada no construtor, `UserId.create(rawId)` retornando `Result`, união discriminada `GetUserError` (`INVALID_ID_FORMAT | USER_NOT_FOUND | STORAGE_UNAVAILABLE`), `Ok(user)` / `Err(...)`.
