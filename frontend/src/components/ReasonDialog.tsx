import { useState } from "react";

type Props = {
  open: boolean;
  title: string;
  description: string;
  confirmLabel?: string;
  busy?: boolean;
  onConfirm: (reason: string) => void;
  onCancel: () => void;
};
export default function ReasonDialog({
  open,
  title,
  description,
  confirmLabel = "Continue",
  busy = false,
  onConfirm,
  onCancel,
}: Props) {
  const [reason, setReason] = useState("");
  if (!open) return null;
  return (
    <div className="dialog-backdrop">
      <section
        className="confirm-dialog"
        role="dialog"
        aria-modal="true"
        aria-labelledby="reason-title"
      >
        <h2 id="reason-title">{title}</h2>
        <p>{description}</p>
        <label htmlFor="action-reason">Reason</label>
        <textarea
          id="action-reason"
          rows={4}
          maxLength={500}
          value={reason}
          onChange={(event) => setReason(event.target.value)}
          aria-describedby="reason-hint"
        />
        <small id="reason-hint">Enter at least 3 characters.</small>
        <div className="dialog-actions">
          <button
            className="btn btn-ghost"
            type="button"
            disabled={busy}
            onClick={() => {
              setReason("");
              onCancel();
            }}
          >
            Cancel
          </button>
          <button
            className="btn btn-danger"
            type="button"
            disabled={busy || reason.trim().length < 3}
            onClick={() => {
              onConfirm(reason.trim());
              setReason("");
            }}
          >
            {busy ? "Please wait…" : confirmLabel}
          </button>
        </div>
      </section>
    </div>
  );
}
