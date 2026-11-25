import type { PageResult } from "../types/common"
import type { AdminGroupRead, AdminUserDetail, AdminUserRead, BulkBanRequest, BulkIds, BulkResult, Stats } from "../types/admin"
import type { UserRole } from "../types/user"
import type { RentalRead, RentalStatus } from "../types/rental"
import { request } from "./client"

type PageFilters = { page?: number; size?: number; q?: string }
export type UserFilters = PageFilters & { role?: UserRole; status?: "active" | "banned"; sort?: "created_at" | "full_name" | "email"; order?: "asc" | "desc" }
export type RentalFilters = PageFilters & { status?: RentalStatus; start_from?: string; end_to?: string; owner_id?: number; group_id?: number }
export type GroupFilters = PageFilters & { owner_id?: number }
function query(values: object): string { const params = new URLSearchParams(); Object.entries(values).forEach(([key, value]) => { if (value !== undefined && value !== "") params.set(key, String(value)) }); const text = params.toString(); return text ? `?${text}` : "" }
export const getAdminStats = (): Promise<Stats> => request("/api/v1/admin/stats")
export const listAdminUsers = (filters: UserFilters = {}): Promise<PageResult<AdminUserRead>> => request(`/api/v1/admin/users${query(filters)}`)
export const getAdminUser = (id: number): Promise<AdminUserDetail> => request(`/api/v1/admin/users/${id}`)
export const banUser = (id: number, reason: string): Promise<AdminUserRead> => request(`/api/v1/admin/users/${id}/ban`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ reason }) })
export const unbanUser = (id: number): Promise<AdminUserRead> => request(`/api/v1/admin/users/${id}/unban`, { method: "POST" })
export const changeUserRole = (id: number, role: UserRole): Promise<AdminUserRead> => request(`/api/v1/admin/users/${id}/role`, { method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ role }) })
export const revokeUserSessions = (id: number): Promise<void> => request(`/api/v1/admin/users/${id}/sessions`, { method: "DELETE" })
export const bulkBanUsers = (data: BulkBanRequest): Promise<BulkResult> => request("/api/v1/admin/users/bulk-ban", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) })
export const bulkUnbanUsers = (data: BulkIds): Promise<BulkResult> => request("/api/v1/admin/users/bulk-unban", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) })
export const listAdminRentals = (filters: RentalFilters = {}): Promise<PageResult<RentalRead>> => request(`/api/v1/admin/rentals${query(filters)}`)
export const deleteAdminRental = (id: number): Promise<BulkResult> => request(`/api/v1/admin/rentals/${id}`, { method: "DELETE" })
export const bulkDeleteAdminRentals = (data: BulkIds): Promise<BulkResult> => request("/api/v1/admin/rentals/bulk-delete", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) })
export const listAdminGroups = (filters: GroupFilters = {}): Promise<PageResult<AdminGroupRead>> => request(`/api/v1/admin/groups${query(filters)}`)
export const deleteAdminGroup = (id: number): Promise<BulkResult> => request(`/api/v1/admin/groups/${id}`, { method: "DELETE" })
export const bulkDeleteAdminGroups = (data: BulkIds): Promise<BulkResult> => request("/api/v1/admin/groups/bulk-delete", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) })
