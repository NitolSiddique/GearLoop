import { useState, type FormEvent } from "react"
import { Link, useNavigate } from "react-router-dom"
import ErrorBanner from "../../components/ErrorBanner"
import FormField from "../../components/FormField"
import { register } from "../../services/auth"
import { ApiError } from "../../services/client"
import type { FieldError } from "../../types/common"

export default function Register() {
  const [fullName, setName] = useState("")
  const [email, setEmail] = useState("")
  const [phone, setPhone] = useState("")
  const [password, setPassword] = useState("")
  const [error, setError] = useState("")
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({})
  const [busy, setBusy] = useState(false)
  const navigate = useNavigate()

  async function submit(e: FormEvent) {
    e.preventDefault()
    setBusy(true)
    setError("")
    setFieldErrors({})
    try {
      await register({
        full_name: fullName,
        email,
        phone: phone || null,
        password,
      })
      navigate("/login", { state: { notice: "Account created. Please log in." } })
    } catch (caught) {
      if (caught instanceof ApiError) {
        setError(caught.detail)
        setFieldErrors(
          Object.fromEntries(
            caught.fieldErrors.map((issue: FieldError) => [issue.field, issue.message]),
          ),
        )
      } else {
        setError("Unable to create account")
      }
    } finally {
      setBusy(false)
    }
  }

  return (
    <section className="auth-card">
      <p className="eyebrow">JOIN THE COMMUNITY</p>
      <h1>Create your account</h1>
      {error && <ErrorBanner message={error} />}
      <form onSubmit={(e) => void submit(e)}>
        <FormField
          label="Full name"
          htmlFor="register-full-name"
          error={fieldErrors.full_name}
        >
          <input
            id="register-full-name"
            required
            maxLength={120}
            autoComplete="name"
            value={fullName}
            onChange={(e) => {
              setName(e.target.value)
              setFieldErrors((current) => ({ ...current, full_name: "" }))
            }}
            aria-invalid={Boolean(fieldErrors.full_name)}
          />
        </FormField>
        <FormField
          label="Email"
          htmlFor="register-email"
          error={fieldErrors.email}
        >
          <input
            id="register-email"
            type="email"
            required
            autoComplete="email"
            value={email}
            onChange={(e) => {
              setEmail(e.target.value)
              setFieldErrors((current) => ({ ...current, email: "" }))
            }}
            aria-invalid={Boolean(fieldErrors.email)}
          />
        </FormField>
        <FormField
          label="Phone (optional)"
          htmlFor="register-phone"
          error={fieldErrors.phone}
        >
          <input
            id="register-phone"
            type="tel"
            autoComplete="tel"
            value={phone}
            onChange={(e) => {
              setPhone(e.target.value)
              setFieldErrors((current) => ({ ...current, phone: "" }))
            }}
            aria-invalid={Boolean(fieldErrors.phone)}
          />
        </FormField>
        <FormField
          label="Password"
          htmlFor="register-password"
          hint="8–128 characters, with at least one letter and one digit."
          error={fieldErrors.password}
        >
          <input
            id="register-password"
            type="password"
            required
            minLength={8}
            maxLength={128}
            autoComplete="new-password"
            value={password}
            onChange={(e) => {
              setPassword(e.target.value)
              setFieldErrors((current) => ({ ...current, password: "" }))
            }}
            aria-invalid={Boolean(fieldErrors.password)}
          />
        </FormField>
        <button className="btn btn-primary btn-full" type="submit" disabled={busy}>
          {busy ? "Creating…" : "Create account"}
        </button>
      </form>
      <p className="muted">
        Already registered? <Link to="/login">Log in</Link>
      </p>
    </section>
  )
}
