import { useEffect, useState } from "react";
import { useAuth } from "../auth/AuthContext";
import ErrorBanner from "./ErrorBanner";
import ReasonDialog from "./ReasonDialog";
import type { RentalRead } from "../types/rental";
import {
  approveRental,
  issueRental,
  rejectRental,
  returnRental,
} from "../services/rentals";
export default function AdminRentalActions({
  rental,
  onUpdated,
}: {
  rental: RentalRead;
  onUpdated: (rental: RentalRead) => void;
}) {
  const { user, can } = useAuth();
  const [reason, setReason] = useState(false);
  const [notes, setNotes] = useState("");
  const [deposit, setDeposit] = useState(false);
  const [returnDate, setReturnDate] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  useEffect(() => {
    setNotes("");
    setReturnDate("");
    setDeposit(false);
  }, [rental.id, rental.status]);
  const enabled =
    can("rental:approve") || can("rental:issue") || can("rental:return");
  async function run(action: () => Promise<RentalRead>) {
    setBusy(true);
    setError("");
    try {
      onUpdated(await action());
    } catch (e) {
      setError(e instanceof Error ? e.message : "Rental action failed.");
    } finally {
      setBusy(false);
    }
  }
  if (!enabled) return null;
  return (
    <section className="card admin-rental-actions">
      <h2>Admin actions</h2>
      {error && <ErrorBanner message={error} />}
      {rental.status === "PENDING" && can("rental:approve") && (
        <div className="admin-actions">
          {/* Admins may moderate other rentals, but not approve their own. */}
          <button
            className="btn btn-primary"
            disabled={busy || rental.owner_id === user?.id}
            title={
              rental.owner_id === user?.id
                ? "Admins cannot approve their own rental"
                : ""
            }
            onClick={() => void run(() => approveRental(rental.id))}
          >
            Approve
          </button>
          <button
            className="btn btn-danger"
            disabled={busy}
            onClick={() => setReason(true)}
          >
            Reject
          </button>
        </div>
      )}
      {rental.status === "APPROVED" && can("rental:issue") && (
        <form
          className="admin-inline-form"
          onSubmit={(e) => {
            e.preventDefault();
            void run(() =>
              issueRental(rental.id, {
                notes: notes || null,
                deposit_received: deposit,
              }),
            );
          }}
        >
          <label>
            Issue notes
            <textarea
              value={notes}
              maxLength={1000}
              onChange={(e) => setNotes(e.target.value)}
            />
          </label>
          <label className="check-label">
            <input
              type="checkbox"
              checked={deposit}
              onChange={(e) => setDeposit(e.target.checked)}
            />{" "}
            Deposit received
          </label>
          <button className="btn btn-primary" disabled={busy}>
            Issue rental
          </button>
        </form>
      )}
      {rental.status === "ISSUED" && can("rental:return") && (
        <form
          className="admin-inline-form"
          onSubmit={(e) => {
            e.preventDefault();
            void run(() =>
              returnRental(rental.id, {
                return_date: returnDate || null,
                notes: notes || null,
              }),
            );
          }}
        >
          <label>
            Return date (optional)
            <input
              type="date"
              value={returnDate}
              onChange={(e) => setReturnDate(e.target.value)}
            />
          </label>
          <label>
            Return notes
            <textarea
              value={notes}
              maxLength={1000}
              onChange={(e) => setNotes(e.target.value)}
            />
          </label>
          <button className="btn btn-primary" disabled={busy}>
            Mark returned
          </button>
        </form>
      )}
      {rental.late_fee !== null && (
        <p>
          Late fee: <strong>${rental.late_fee}</strong>
        </p>
      )}
      <ReasonDialog
        open={reason}
        title="Reject rental"
        description="Provide a reason for rejecting this request."
        confirmLabel="Reject rental"
        busy={busy}
        onConfirm={(text) => {
          setReason(false);
          void run(() => rejectRental(rental.id, { reason: text }));
        }}
        onCancel={() => setReason(false)}
      />
    </section>
  );
}
