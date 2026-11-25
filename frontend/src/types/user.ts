export type UserRole = "USER" | "ADMIN"
export interface UserRead { id: number; full_name: string; email: string; phone: string | null; role: UserRole; created_at: string }
export interface MeRead extends UserRead { permissions: string[] }
export type User = MeRead
export interface RegisterRequest { full_name: string; email: string; phone?: string | null; password: string }
export interface TokenResponse { access_token: string; token_type: string; expires_in: number; user: MeRead }
export interface ProfileUpdate { full_name?: string; phone?: string | null }
export interface ChangePasswordRequest { current_password: string; new_password: string }
export interface SessionRead { id: number; created_at: string; last_used_at: string | null; expires_at: string; user_agent: string | null; ip_address: string | null; is_current: boolean }
