export type PageResult<T> = { items: T[]; total: number; page: number; size: number }
export type FieldError = { field: string; message: string }
