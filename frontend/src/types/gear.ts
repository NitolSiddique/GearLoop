export type Category = { id: number; name: string; description: string | null; is_active: boolean; created_at: string; updated_at: string }
export type CategoryInput = { name: string; description?: string | null }
