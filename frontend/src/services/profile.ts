import { request } from "./client"
import type { ChangePasswordRequest, MeRead, ProfileUpdate, SessionRead } from "../types/user"

export function getProfile(): Promise<MeRead> {
  return request<MeRead>("/api/v1/auth/me")
}

export function updateProfile(data: ProfileUpdate): Promise<MeRead> {
  return request<MeRead>("/api/v1/auth/me", {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  })
}

export function changePassword(data: ChangePasswordRequest): Promise<void> {
  return request<void>("/api/v1/auth/change-password", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  })
}

export function getSessions(): Promise<SessionRead[]> {
  return request<SessionRead[]>("/api/v1/auth/sessions")
}

export function revokeSession(id: string): Promise<void> {
  return request<void>(`/api/v1/auth/sessions/${encodeURIComponent(id)}`, { method: "DELETE" })
}

export function revokeOtherSessions(): Promise<void> {
  return request<void>("/api/v1/auth/sessions/revoke-others", { method: "POST" })
}
