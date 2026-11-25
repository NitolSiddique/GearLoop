import { request } from "./client"
import type { Category, CategoryInput } from "../types/gear"
const BASE = "/api/v1/categories"
export function listCategories(): Promise<Category[]> { return request<Category[]>(BASE) }
export const getCategory = (id: number) => request<Category>(`${BASE}/${id}`)
export const createCategory = (data: CategoryInput) => request<Category>(BASE, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) })
export const updateCategory = (id: number, data: CategoryInput) => request<Category>(`${BASE}/${id}`, { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) })
export const deleteCategory = (id: number) => request<void>(`${BASE}/${id}`, { method: "DELETE" })
