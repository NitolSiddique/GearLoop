import type { FieldError } from "../types/common"
import type { TokenResponse } from "../types/user"

let accessToken: string | null = null
let refreshFlight: Promise<boolean> | null = null
let endSession: ((message: string) => void) | null = null

export function setToken(value: string | null): void { accessToken = value }
export function setSessionEndHandler(handler: (message: string) => void): void { endSession = handler }

export class ApiError extends Error {
  constructor(readonly status: number, readonly detail: string, readonly fieldErrors: FieldError[] = []) {
    super(detail)
    this.name = "ApiError"
  }
}

async function apiError(response: Response): Promise<ApiError> {
  const body: unknown = await response.json().catch(() => null)
  if (typeof body === "object" && body !== null) {
    const data = body as { detail?: unknown; errors?: FieldError[] }
    const detail = typeof data.detail === "string" ? data.detail : "Request failed"
    const fieldErrors = Array.isArray(data.errors) ? data.errors : []
    return new ApiError(response.status, detail, fieldErrors)
  }
  return new ApiError(response.status, "Request failed")
}

const wait = (ms: number) => new Promise<void>(resolve => window.setTimeout(resolve, ms))

export async function refreshWithRetry(): Promise<TokenResponse> {
  let response = await fetch("/api/v1/auth/refresh", { method: "POST", credentials: "include" })
  if (!response.ok) {
    const error = await apiError(response)
    if (response.status === 401 && error.detail === "Refresh token was just rotated, retry") {
      await wait(500)
      response = await fetch("/api/v1/auth/refresh", { method: "POST", credentials: "include" })
    } else {
      throw error
    }
  }
  if (!response.ok) throw await apiError(response)
  const data = await response.json() as TokenResponse
  accessToken = data.access_token
  return data
}

async function refreshOnce(): Promise<boolean> {
  try {
    await refreshWithRetry()
    return true
  } catch {
    return false
  }
}

function refresh(): Promise<boolean> {
  if (!refreshFlight) refreshFlight = refreshOnce().catch(() => false).finally(() => { refreshFlight = null })
  return refreshFlight
}

export async function request<T>(url: string, init: RequestInit = {}): Promise<T> {
  if (!url.startsWith("/api/v1/")) throw new Error("API requests must use a relative /api/v1 URL")
  const send = () => fetch(url, {
    ...init,
    credentials: "include",
    headers: { ...Object.fromEntries(new Headers(init.headers).entries()), ...(accessToken ? { Authorization: `Bearer ${accessToken}` } : {}) },
  })
  let response = await send()
  if (response.status === 401 && !url.startsWith("/api/v1/auth/")) {
    if (await refresh()) response = await send()
    else { accessToken = null; endSession?.("Your session expired, please log in again") }
  }
  if (!response.ok) {
    const error = await apiError(response)
    if (response.status === 403 && error.detail === "Account is banned") {
      accessToken = null
      endSession?.("Your account has been banned")
    }
    throw error
  }
  if (response.status === 204) return undefined as T
  return response.json() as Promise<T>
}

export async function requestBlob(url: string, init: RequestInit = {}): Promise<Blob> {
  if (!url.startsWith("/api/v1/")) throw new Error("API requests must use a relative /api/v1 URL")
  const send = () => fetch(url, { ...init, credentials: "include", headers: { ...Object.fromEntries(new Headers(init.headers).entries()), ...(accessToken ? { Authorization: `Bearer ${accessToken}` } : {}) } })
  let response = await send()
  if (response.status === 401) {
    if (await refresh()) response = await send()
    else { accessToken = null; endSession?.("Your session expired, please log in again") }
  }
  if (!response.ok) {
    const error = await apiError(response)
    if (response.status === 403 && error.detail === "Account is banned") {
      accessToken = null
      endSession?.("Your account has been banned")
    }
    throw error
  }
  return response.blob()
}
