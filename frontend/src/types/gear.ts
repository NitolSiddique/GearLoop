export interface Category { id: number; name: string; description: string | null; is_active: boolean; created_at: string; updated_at: string }
export interface CategoryCreate { name: string; description?: string | null }
export type CategoryInput = CategoryCreate
export interface GearRead { id: number; category_id: number; category_name: string | null; name: string; size_model: string | null; description: string | null; daily_rate: number; deposit_amount: number; condition: string; status: string; is_active: boolean; image_url?: string | null; created_at: string }
export interface BookedRange { start_date: string; end_date: string }
export interface GearCreate { category_id: number; name: string; size_model?: string | null; description?: string | null; daily_rate: number; deposit_amount: number; condition: string; status?: string; image_url?: string | null }
export type GearUpdate = Partial<GearCreate>
export interface GearStatusUpdate { status: string }

