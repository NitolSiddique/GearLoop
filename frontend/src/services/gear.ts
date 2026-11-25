import type { BookedRange, GearRead } from "../types/gear"
import { request } from "./client"

export interface GearPage {
  items: GearRead[]
  total: number
  page: number
  size: number
}

export interface GearFilters {
  q?: string
  category_id?: number
  min_price?: number
  max_price?: number
  status?: "AVAILABLE" | "MAINTENANCE" | "RETIRED"
  available_from?: string
  available_to?: string
  sort?: "name" | "daily_rate" | "created_at"
  order?: "asc" | "desc"
  page?: number
  size?: number
}

export function listGear(filters: GearFilters = {}): Promise<GearPage> {
  const params = new URLSearchParams()
  for (const [key, value] of Object.entries(filters)) {
    if (value !== undefined && value !== "") params.set(key, String(value))
  }
  const query = params.toString()
  return request<GearPage>(`/api/v1/gear${query ? `?${query}` : ""}`)
}

export function getGear(id: number): Promise<GearRead> {
  return request<GearRead>(`/api/v1/gear/${id}`)
}

export function getGearAvailability(id: number): Promise<BookedRange[]> {
  return request<BookedRange[]>(`/api/v1/gear/${id}/availability`)
}
