import type { FieldError } from "../types/common"
let token: string | null = null
let refreshFlight: Promise<boolean> | null = null
let onSessionEnd: ((message: string) => void) | null = null
export const setToken = (value: string | null) => { token = value }
export const setSessionEndHandler = (handler: (message: string) => void) => { onSessionEnd = handler }
export class ApiError extends Error {
  constructor(public status: number, public detail: string, public fieldErrors: FieldError[] = []) { super(detail) }
}
async function refresh(): Promise<boolean> {
  if (!refreshFlight) refreshFlight = fetch("/api/v1/auth/refresh", { method: "POST", credentials: "same-origin" }).then(async response => {
    if (!response.ok) return false
    const data = await response.json() as { access_token: string }
    token = data.access_token
    return true
  }).catch(() => false).finally(() => { refreshFlight = null })
  return refreshFlight
}
async function parseError(response: Response): Promise<ApiError> {
  const body = await response.json().catch(() => ({})) as { detail?: unknown; errors?: FieldError[] }
  return new ApiError(response.status, typeof body.detail === "string" ? body.detail : "Request failed", body.errors ?? [])
}
export async function request<T>(url: string, init: RequestInit = {}): Promise<T> {
  const send = () => fetch(url, { ...init, credentials: "same-origin", headers: { ...Object.fromEntries(new Headers(init.headers).entries()), ...(token ? { Authorization: `Bearer ${token}` } : {}) } })
  let response = await send()
  if (response.status === 401 && !url.endsWith("/auth/refresh") && await refresh()) response = await send()
  if (!response.ok) {
    const error = await parseError(response)
    if (error.status === 401) { token = null; onSessionEnd?.("Your session expired, please log in again") }
    if (error.status === 403 && error.detail === "Account is banned") { token = null; onSessionEnd?.("Your account has been banned") }
    throw error
  }
  if (response.status === 204) return undefined as T
  return response.json() as Promise<T>
}
