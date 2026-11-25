export type User = { id: number; full_name: string; email: string; phone: string | null; role: "USER" | "ADMIN"; created_at: string; permissions: string[] }
