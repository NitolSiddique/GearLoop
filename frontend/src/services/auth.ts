import { request, setToken } from "./client"
import type { User } from "../types/user"
export type AuthResponse = { access_token: string; token_type: string; expires_in: number; user: User }
export async function login(email: string, password: string): Promise<AuthResponse> {
  const form = new URLSearchParams({ username: email, password })
  const result = await request<AuthResponse>("/api/v1/auth/login", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: form })
  setToken(result.access_token); return result
}
export async function restore(): Promise<AuthResponse> {
  const result = await request<AuthResponse>("/api/v1/auth/refresh", { method: "POST" }); setToken(result.access_token); return result
}
export async function logout(): Promise<void> { try { await request<void>("/api/v1/auth/logout", { method: "POST" }) } finally { setToken(null) } }
