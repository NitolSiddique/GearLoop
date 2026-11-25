import { request, setToken } from "./client"
import type { MeRead, RegisterRequest, TokenResponse, UserRead } from "../types/user"

export type AuthResponse = TokenResponse

export async function login(email: string, password: string): Promise<AuthResponse> {
  const body = new URLSearchParams({ username: email, password })
  const result = await request<AuthResponse>("/api/v1/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body,
  })
  setToken(result.access_token)
  return result
}

export async function register(data: RegisterRequest): Promise<UserRead> {
  return request<UserRead>("/api/v1/auth/register", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  })
}

export async function refresh(): Promise<AuthResponse> {
  const result = await request<AuthResponse>("/api/v1/auth/refresh", { method: "POST" })
  setToken(result.access_token)
  return result
}

export const restore = refresh

export async function logout(): Promise<void> {
  try { await request<void>("/api/v1/auth/logout", { method: "POST" }) }
  finally { setToken(null) }
}

export function me(): Promise<MeRead> { return request<MeRead>("/api/v1/auth/me") }
