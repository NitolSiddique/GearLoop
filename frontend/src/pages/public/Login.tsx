import { useState, type FormEvent } from "react"
import { Link, useLocation } from "react-router-dom"
import { useAuth } from "../../auth/AuthContext"
import ErrorBanner from "../../components/ErrorBanner"
import FormField from "../../components/FormField"
import PasswordInput from "../../components/PasswordInput"
import { ApiError } from "../../services/client"

export default function Login() {
  const { login, message, clearMessage } = useAuth()
  const location = useLocation()
  const locationNotice = (location.state as { notice?: string } | null)?.notice ?? ""
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [error, setError] = useState("")
  const [busy, setBusy] = useState(false)

  async function submit(e: FormEvent) {
    e.preventDefault()
    setBusy(true)
    setError("")
    clearMessage()
    try {
      await login(email, password)
    } catch (x) {
      setError(x instanceof ApiError ? x.detail : "Unable to sign in")
    } finally {
      setBusy(false)
    }
  }

  const notice = message || (!error ? locationNotice : "")

  return (
    <div className="auth-split">
      <aside className="auth-visual" aria-hidden="true">
        <p className="eyebrow">GEARLOOP MEMBER ACCESS</p>
        <h2>Pack light. Go farther.</h2>
        <p>Reserve alpine tents, packs, and backcountry essentials with flexible daily rates.</p>
      </aside>
      <section className="auth-card auth-panel">
        <p className="eyebrow">WELCOME BACK</p>
        <h1>Log in to GearLoop</h1>
        <p className="muted">Find the gear for your next trip.</p>
        {notice && (
          <div className="notice" role="alert">
            {notice}
          </div>
        )}
        {error && <ErrorBanner message={error} />}
        <form onSubmit={(e) => void submit(e)}>
          <FormField label="Email" htmlFor="login-email">
            <input
              id="login-email"
              type="email"
              autoComplete="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </FormField>
          <FormField label="Password" htmlFor="login-password">
            <PasswordInput
              id="login-password"
              autoComplete="current-password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </FormField>
          <button className="btn btn-primary full" type="submit" disabled={busy}>
            {busy ? "Signing in…" : "Log in"}
          </button>
        </form>
        <div className="auth-footer-links">
          <p className="muted">
            New to GearLoop? <Link to="/register">Create an account</Link>
          </p>
          <Link className="auth-admin-link" to="/admin/login">
            Admin Portal Login →
          </Link>
        </div>
      </section>
    </div>
  )
}
