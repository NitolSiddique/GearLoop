import type { PageResult } from "../types/common"
import type { AssignRequest, RentalCreate, RentalRead, RentalStatus } from "../types/rental"
import type { GroupCreate, GroupDetail, GroupSummary, GroupUpdate, MemberAdd, MemberRead, MemberUpdate } from "../types/group"
import { request } from "./client"

export interface GroupRentalFilters {
  status?: RentalStatus
  page?: number
  size?: number
}

const json = (method: string, value?: unknown): RequestInit => ({
  method,
  ...(value === undefined ? {} : { headers: { "Content-Type": "application/json" }, body: JSON.stringify(value) }),
})

export function listGroups(): Promise<GroupSummary[]> {
  return request<GroupSummary[]>("/api/v1/groups")
}

export function createGroup(data: GroupCreate): Promise<GroupDetail> {
  return request<GroupDetail>("/api/v1/groups", json("POST", data))
}

export function getGroup(id: number): Promise<GroupDetail> {
  return request<GroupDetail>(`/api/v1/groups/${id}`)
}

export function updateGroup(id: number, data: GroupUpdate): Promise<GroupDetail> {
  return request<GroupDetail>(`/api/v1/groups/${id}`, json("PUT", data))
}

export function deleteGroup(id: number): Promise<void> {
  return request<void>(`/api/v1/groups/${id}`, { method: "DELETE" })
}

export function addGroupMember(id: number, data: MemberAdd): Promise<MemberRead> {
  return request<MemberRead>(`/api/v1/groups/${id}/members`, json("POST", data))
}

export function updateGroupMember(groupId: number, userId: number, data: MemberUpdate): Promise<MemberRead> {
  return request<MemberRead>(`/api/v1/groups/${groupId}/members/${userId}`, json("PATCH", data))
}

export function removeGroupMember(groupId: number, userId: number): Promise<void> {
  return request<void>(`/api/v1/groups/${groupId}/members/${userId}`, { method: "DELETE" })
}

export function listGroupRentals(groupId: number, filters: GroupRentalFilters = {}): Promise<PageResult<RentalRead>> {
  const params = new URLSearchParams()
  if (filters.status) params.set("status", filters.status)
  if (filters.page !== undefined) params.set("page", String(filters.page))
  if (filters.size !== undefined) params.set("size", String(filters.size))
  const query = params.toString()
  return request<PageResult<RentalRead>>(`/api/v1/groups/${groupId}/rentals${query ? `?${query}` : ""}`)
}

export function createGroupRental(groupId: number, data: RentalCreate): Promise<RentalRead> {
  return request<RentalRead>(`/api/v1/groups/${groupId}/rentals`, json("POST", data))
}

export function assignGroupRental(rentalId: number, data: AssignRequest): Promise<RentalRead> {
  return request<RentalRead>(`/api/v1/rentals/${rentalId}/assignments`, json("PUT", data))
}
