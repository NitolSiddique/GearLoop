import type { GroupSummary } from "./group"
import type { RentalRead } from "./rental"
import type { SessionRead, UserRole } from "./user"
export interface BulkSkip { id: number; reason: string }
export interface BulkResult { applied: number[]; skipped: BulkSkip[] }
export interface BulkIds { ids: number[] }
export interface BanRequest { reason: string }
export interface BulkBanRequest extends BulkIds { reason: string }
export interface RoleChange { role: UserRole }
export interface AdminUserRead { id: number; full_name: string; email: string; phone: string | null; role: UserRole; is_banned: boolean; ban_reason: string | null; banned_at: string | null; last_login_at: string | null; created_at: string }
export interface AdminUserDetail extends AdminUserRead { rentals: RentalRead[]; rental_count: number; groups: GroupSummary[]; sessions: SessionRead[]; recent_activity: AuditRead[] }
export interface AdminGroupRead { id: number; name: string; description: string | null; owner_id: number; owner_name: string; member_count: number; created_at: string }
export interface AuditRead { id: number; user_id: number | null; user_email: string | null; action: string; entity_type: string | null; entity_id: number | null; success: boolean; ip_address: string | null; user_agent: string | null; details: string | null; created_at: string }
export interface Stats { total_users: number; active_users: number; banned_users: number; total_gear: number; available_gear: number; total_rentals: number; pending_rentals: number; overdue_rentals: number }
export interface IpFailures { ip_address: string; count: number }
export interface AccountFailures { email: string; count: number }
export interface SecurityOverview { period_days: number; failed_by_ip: IpFailures[]; failed_by_account: AccountFailures[] }
