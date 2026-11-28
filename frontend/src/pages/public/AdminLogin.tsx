import { useState, type FormEvent } from "react"
import { Link, useNavigate } from "react-router-dom"
import { useAuth } from "../../auth/AuthContext"
import FormField from "../../components/FormField"
import PasswordInput from "../../components/PasswordInput"
import { login as authLogin, logout as authLogout, me as authMe } from "../../services/auth"
import { ApiError } from "../../services/client"

export default function AdminLogin() {
  const { login: setAuthContextLogin } = useAuth()
  const navigate = useNavigate()
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [error, setError] = useState("")
  const [busy, setBusy] = useState(false)

  async function submit(e: FormEvent) {
    e.preventDefault()
    setBusy(true)
    setError("")
    try {
      await authLogin(email, password)
      const user = await authMe()
      if (user.role !== "ADMIN") {
        await authLogout()
        setError("Admin privileges required. Please sign in through the Member Login page.")
        return
      }
      await setAuthContextLogin(email, password)
      navigate("/admin", { replace: true })
    } catch (x) {
      setError(x instanceof ApiError ? x.detail : "Unable to sign in")
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="admin-login-wrap">
      <section className="admin-login-card">
        <span className="admin-shield-badge">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
            <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
          </svg>
          Restricted Access
        </span>
        <h1>GearLoop Admin Portal</h1>
        <p className="admin-login-subtitle">Sign in with an administrator account to manage inventory, rentals, and security.</p>
        {error && (
          <div className="error" role="alert" style={{ marginBottom: "1rem" }}>
            {error}
          </div>
        )}
        <form onSubmit={(e) => void submit(e)}>
          <FormField label="Admin Email" htmlFor="admin-login-email">
            <input
              id="admin-login-email"
              type="email"
              autoComplete="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </FormField>
          <FormField label="Password" htmlFor="admin-login-password">
            <PasswordInput
              id="admin-login-password"
              autoComplete="current-password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </FormField>
          <button className="btn btn-primary full" type="submit" disabled={busy}>
            {busy ? "Verifying…" : "Sign in to Admin Portal"}
          </button>
        </form>
        <Link className="admin-back-link" to="/login">
          ← Back to Member Login
        </Link>
      </section>
    </div>
  )
}
