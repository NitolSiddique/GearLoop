import type { ReactNode } from "react"
type Props = { title: string; description?: string; action?: ReactNode }
export default function EmptyState({ title, description, action }: Props) {
  return <section className="empty-state" aria-live="polite"><div className="empty-state-mark" aria-hidden="true">⌕</div><h2>{title}</h2>{description && <p className="muted">{description}</p>}{action}</section>
}
