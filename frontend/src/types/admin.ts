export type BulkResult = { applied: number[]; skipped: { id: number; reason: string }[] }
