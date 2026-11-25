import type { ReactNode } from "react"
type Props = { label: string; htmlFor: string; hint?: string; error?: string; children: ReactNode }
export default function FormField({ label, htmlFor, hint, error, children }: Props) {
  return <div className="field"><label htmlFor={htmlFor}>{label}</label>{children}{hint && <small className="hint">{hint}</small>}{error && <small className="form-error" role="alert">{error}</small>}</div>
}
