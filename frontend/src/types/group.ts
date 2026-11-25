import type { RentalRead } from "./rental"
export type GroupRole = "owner" | "member" | "admin"
export interface MyPermissions { create: boolean; update: boolean; assign: boolean }
export interface GroupSummary { id: number; name: string; description: string | null; owner_id: number; member_count: number }
export interface MemberRead { user_id: number; full_name: string; email: string; role: GroupRole; can_create: boolean; can_update: boolean; can_assign: boolean }
export interface GroupDetail extends GroupSummary { my_role: GroupRole; my_permissions: MyPermissions; members: MemberRead[]; rentals: RentalRead[] }
export interface GroupCreate { name: string; description?: string | null }
export type GroupUpdate = Partial<GroupCreate>
export interface MemberAdd { email: string; can_create?: boolean; can_update?: boolean; can_assign?: boolean }
export interface MemberUpdate { can_create?: boolean; can_update?: boolean; can_assign?: boolean }
