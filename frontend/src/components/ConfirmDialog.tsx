import { useEffect } from "react"

type Props = {
  open: boolean
  title: string
  description: string
  confirmLabel?: string
  cancelLabel?: string
  busy?: boolean
  onConfirm: () => void
  onCancel: () => void
}

export default function ConfirmDialog({ open, title, description, confirmLabel = "Confirm", cancelLabel = "Keep rental", busy = false, onConfirm, onCancel }: Props) {
  useEffect(() => {
    if (!open) return
    const closeOnEscape = (event: KeyboardEvent) => { if (event.key === "Escape" && !busy) onCancel() }
    window.addEventListener("keydown", closeOnEscape)
    return () => window.removeEventListener("keydown", closeOnEscape)
  }, [open, busy, onCancel])

  if (!open) return null
  return <div className="dialog-backdrop" onMouseDown={event => { if (event.target === event.currentTarget && !busy) onCancel() }}>
    <section className="confirm-dialog" role="alertdialog" aria-modal="true" aria-labelledby="confirm-title" aria-describedby="confirm-description">
      <h2 id="confirm-title">{title}</h2>
      <p id="confirm-description">{description}</p>
      <div className="dialog-actions">
        <button className="btn btn-ghost" type="button" onClick={onCancel} disabled={busy}>{cancelLabel}</button>
        <button className="btn btn-danger" type="button" onClick={onConfirm} disabled={busy}>{busy ? "Please wait…" : confirmLabel}</button>
      </div>
    </section>
  </div>
}
