import type { PageResult } from "../types/common"
import type { RentalCreate, RentalRead, RentalStatus, RentalUpdate } from "../types/rental"
import { request } from "./client"

export interface MyRentalFilters {
  status?: RentalStatus
  page?: number
  size?: number
}

export function createRental(data: RentalCreate): Promise<RentalRead> {
  return request<RentalRead>("/api/v1/rentals", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  })
}

export function listMyRentals(filters: MyRentalFilters = {}): Promise<PageResult<RentalRead>> {
  const params = new URLSearchParams()
  if (filters.status) params.set("status", filters.status)
  if (filters.page !== undefined) params.set("page", String(filters.page))
  if (filters.size !== undefined) params.set("size", String(filters.size))
  const query = params.toString()
  return request<PageResult<RentalRead>>(`/api/v1/rentals/me${query ? `?${query}` : ""}`)
}

export function getRental(id: number): Promise<RentalRead> {
  return request<RentalRead>(`/api/v1/rentals/${id}`)
}

export function updateRental(id: number, data: RentalUpdate): Promise<RentalRead> {
  return request<RentalRead>(`/api/v1/rentals/${id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  })
}

export function cancelRental(id: number): Promise<RentalRead> {
  return request<RentalRead>(`/api/v1/rentals/${id}/cancel`, { method: "POST" })
}

export function deleteRental(id: number): Promise<void> {
  return request<void>(`/api/v1/rentals/${id}`, { method: "DELETE" })
}
