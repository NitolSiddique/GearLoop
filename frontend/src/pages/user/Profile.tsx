import { useCallback, useEffect, useState, type FormEvent } from "react"
import { useAuth } from "../../auth/AuthContext"
import ConfirmDialog from "../../components/ConfirmDialog"
import EmptyState from "../../components/EmptyState"
import ErrorBanner from "../../components/ErrorBanner"
import FormField from "../../components/FormField"
import Spinner from "../../components/Spinner"
import { ApiError } from "../../services/client"
import { changePassword, getProfile, getSessions, revokeOtherSessions, revokeSession, updateProfile } from "../../services/profile"
import type { SessionRead } from "../../types/user"

type Tab = "details" | "password" | "sessions"

function messageOf(error: unknown): string {
  return error instanceof ApiError ? error.detail : "Something went wrong. Please try again."
}

function localDate(value: string): string {
  return new Date(value).toLocaleString()
}

export default function Profile() {
  const { user, updateUser } = useAuth()
  const [tab, setTab] = useState<Tab>("details")
  const [name, setName] = useState(user?.full_name ?? "")
  const [phone, setPhone] = useState(user?.phone ?? "")
  const [currentPassword, setCurrentPassword] = useState("")
  const [newPassword, setNewPassword] = useState("")
  const [sessions, setSessions] = useState<SessionRead[]>([])
  const [loadingProfile, setLoadingProfile] = useState(true)
  const [loadingSessions, setLoadingSessions] = useState(false)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState("")
  const [loadError, setLoadError] = useState("")
  const [sessionError, setSessionError] = useState("")
  const [success, setSuccess] = useState("")
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({})
  const [confirm, setConfirm] = useState<{ kind: "one"; session: SessionRead } | { kind: "others" } | null>(null)

  const loadProfile = useCallback(async () => {
    setLoadingProfile(true)
    setLoadError("")
    try {
      const profile = await getProfile()
      updateUser(profile)
      setName(profile.full_name)
      setPhone(profile.phone ?? "")
    } catch (cause) { setLoadError(messageOf(cause)) }
    finally { setLoadingProfile(false) }
  }, [updateUser])

  const loadSessions = useCallback(async () => {
    setLoadingSessions(true)
    setSessionError("")
    try { setSessions(await getSessions()) }
    catch (cause) { setSessionError(messageOf(cause)) }
    finally { setLoadingSessions(false) }
  }, [])

  useEffect(() => { void loadProfile() }, [loadProfile])
  useEffect(() => { if (tab === "sessions") void loadSessions() }, [tab, loadSessions])

  function collectFieldErrors(cause: unknown) {
    if (cause instanceof ApiError) setFieldErrors(Object.fromEntries(cause.fieldErrors.map(item => [item.field, item.message])))
  }

  async function saveDetails(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setSaving(true); setError(""); setSuccess(""); setFieldErrors({})
    try {
      const updated = await updateProfile({ full_name: name.trim(), phone: phone.trim() || null })
      updateUser(updated); setName(updated.full_name); setPhone(updated.phone ?? ""); setSuccess("Your details have been saved.")
    } catch (cause) { setError(messageOf(cause)); collectFieldErrors(cause) }
    finally { setSaving(false) }
  }

  async function savePassword(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setSaving(true); setError(""); setSuccess(""); setFieldErrors({})
    try {
      await changePassword({ current_password: currentPassword, new_password: newPassword })
      setCurrentPassword(""); setNewPassword(""); setSuccess("Your password has been changed.")
    } catch (cause) { setError(messageOf(cause)); collectFieldErrors(cause) }
    finally { setSaving(false) }
  }

  async function confirmRevoke() {
    if (!confirm) return
    setSaving(true); setSessionError("")
    try {
      if (confirm.kind === "one") await revokeSession(confirm.session.id)
      else await revokeOtherSessions()
      setConfirm(null); await loadSessions()
    } catch (cause) { setSessionError(messageOf(cause)) }
    finally { setSaving(false) }
  }

  return <section className="profile-page">
    <header className="profile-header"><p className="eyebrow">Account</p><h1>Profile</h1><p className="muted">Manage your details, password, and signed-in devices.</p></header>
    <div className="profile-tabs" role="tablist" aria-label="Profile sections">
      {([ ["details", "Details"], ["password", "Password"], ["sessions", "Sessions"] ] as const).map(([value, label]) => <button key={value} type="button" role="tab" aria-selected={tab === value} className={tab === value ? "profile-tab active" : "profile-tab"} onClick={() => { setTab(value); setError(""); setSuccess("") }}>{label}</button>)}
    </div>

    {tab !== "sessions" && <>
      {loadingProfile ? <Spinner /> : loadError ? <ErrorBanner message={loadError} onRetry={() => void loadProfile()} /> : <>
        {success && <p className="success-message" role="status">{success}</p>}
        {tab === "details" ? <form className="card profile-form" onSubmit={saveDetails}>
          <h2>Personal details</h2>
          {error && <ErrorBanner message={error} />}
          <FormField label="Full name" htmlFor="profile-name" error={fieldErrors.full_name}><input id="profile-name" autoComplete="name" required minLength={2} maxLength={100} value={name} onChange={event => setName(event.target.value)} /></FormField>
          <FormField label="Email" htmlFor="profile-email" hint="Email address cannot be changed here."><input id="profile-email" type="email" value={user?.email ?? ""} readOnly /></FormField>
          <FormField label="Phone" htmlFor="profile-phone" error={fieldErrors.phone}><input id="profile-phone" type="tel" autoComplete="tel" value={phone} onChange={event => setPhone(event.target.value)} /></FormField>
          <div><button className="btn btn-primary" type="submit" disabled={saving}>{saving ? "Saving…" : "Save details"}</button></div>
        </form> : <form className="card profile-form" onSubmit={savePassword}>
          <h2>Change password</h2>
          {error && <ErrorBanner message={error} />}
          <FormField label="Current password" htmlFor="current-password" error={fieldErrors.current_password}><input id="current-password" type="password" autoComplete="current-password" required value={currentPassword} onChange={event => setCurrentPassword(event.target.value)} /></FormField>
          <FormField label="New password" htmlFor="new-password" hint="Use 8–128 characters, including at least one letter and one digit." error={fieldErrors.new_password}><input id="new-password" type="password" autoComplete="new-password" required minLength={8} maxLength={128} pattern="(?=.*[A-Za-z])(?=.*\d).{8,128}" value={newPassword} onChange={event => setNewPassword(event.target.value)} /></FormField>
          <div><button className="btn btn-primary" type="submit" disabled={saving}>{saving ? "Updating…" : "Update password"}</button></div>
        </form>}
      </>}
    </>}

    {tab === "sessions" && <section className="profile-sessions">
      <div className="profile-session-header"><div><h2>Signed-in sessions</h2><p className="muted">Sign out devices you no longer use.</p></div><button className="btn btn-danger" type="button" onClick={() => setConfirm({ kind: "others" })} disabled={loadingSessions || sessions.every(session => session.is_current)}>Revoke other sessions</button></div>
      {sessionError && <ErrorBanner message={sessionError} onRetry={() => void loadSessions()} />}
      {loadingSessions ? <Spinner /> : sessionError ? null : sessions.length === 0 ? <EmptyState title="No active sessions" description="Your signed-in devices will appear here." /> : <div className="session-list">{sessions.map(session => <article className="session-card" key={session.id}>
        <div className="session-copy"><h3>{session.is_current ? "This device" : session.user_agent || "Unknown device"}</h3><p>{session.ip} · Last active {localDate(session.last_used_at)}</p><small>Signed in {localDate(session.created_at)}</small></div>
        {!session.is_current && <button className="btn btn-ghost" type="button" onClick={() => setConfirm({ kind: "one", session })}>Revoke</button>}
      </article>)}</div>}
    </section>}

    <ConfirmDialog open={!!confirm} title={confirm?.kind === "one" ? "Revoke this session?" : "Revoke other sessions?"} description={confirm?.kind === "one" ? "That device will need to sign in again." : "All other devices will need to sign in again."} confirmLabel="Revoke" cancelLabel="Keep sessions" busy={saving} onConfirm={() => void confirmRevoke()} onCancel={() => setConfirm(null)} />
  </section>
}
