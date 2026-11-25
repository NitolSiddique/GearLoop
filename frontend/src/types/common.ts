export interface PageResult<T> { items: T[]; total: number; page: number; size: number }
export interface FieldError { field: string; message: string }
export interface ApiErrorBody { detail: string; errors?: FieldError[] }
export interface ValidationError { loc: (string | number)[]; msg: string; type: string; input?: unknown; ctx?: Record<string, unknown> }
