import { useCallback, useEffect, useState, type FormEvent } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { useAuth } from "../../auth/AuthContext";
import ConfirmDialog from "../../components/ConfirmDialog";
import EmptyState from "../../components/EmptyState";
import ErrorBanner from "../../components/ErrorBanner";
import FormField from "../../components/FormField";
import Spinner from "../../components/Spinner";
import StatusBadge from "../../components/StatusBadge";
import AdminRentalActions from "../../components/AdminRentalActions";
import { ApiError } from "../../services/client";
import {
  cancelRental,
  deleteRental,
  getRental,
  updateRental,
} from "../../services/rentals";
import type { RentalRead } from "../../types/rental";

type Action = "cancel" | "delete" | null;
const showAmount = (value: number) =>
  `$${new Intl.NumberFormat(undefined, { maximumFractionDigits: 2 }).format(value)}`;
const showDate = (value: string) =>
  new Date(`${value}T00:00:00`).toLocaleDateString();
const deletableStatuses = ["PENDING", "REJECTED", "CANCELLED", "RETURNED"];

function explainError(caught: unknown): string {
  if (caught instanceof ApiError && caught.status === 404)
    return "Rental not found. It may have been removed or you may not have access to it.";
  if (caught instanceof ApiError && caught.status === 403)
    return "You don't have permission to view or change this rental.";
  return caught instanceof Error
    ? caught.message
    : "We couldn't load this rental.";
}

export default function RentalDetail() {
  const { id: rawId } = useParams();
  const id = Number(rawId);
  const navigate = useNavigate();
  const { user } = useAuth();
  const [rental, setRental] = useState<RentalRead | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [actionError, setActionError] = useState("");
  const [confirmAction, setConfirmAction] = useState<Action>(null);
  const [saving, setSaving] = useState(false);
  const [editingDates, setEditingDates] = useState(false);
  const [editDates, setEditDates] = useState({ start_date: "", end_date: "" });
  const [editError, setEditError] = useState("");

  const load = useCallback(async () => {
    if (!Number.isInteger(id) || id < 1) {
      setError("Rental not found.");
      setLoading(false);
      return;
    }
    setLoading(true);
    setError("");
    try {
      setRental(await getRental(id));
    } catch (caught) {
      setError(explainError(caught));
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => {
    void load();
  }, [load]);

  async function runAction() {
    if (!rental || !confirmAction) return;
    setSaving(true);
    setActionError("");
    try {
      if (confirmAction === "cancel") setRental(await cancelRental(rental.id));
      else {
        await deleteRental(rental.id);
        navigate("/my-rentals", { replace: true });
        return;
      }
      setConfirmAction(null);
    } catch (caught) {
      setActionError(explainError(caught));
      setConfirmAction(null);
    } finally {
      setSaving(false);
    }
  }

  async function saveDates(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!rental) return;
    if (
      !editDates.start_date ||
      !editDates.end_date ||
      editDates.end_date <= editDates.start_date
    ) {
      setEditError("Choose a start date and an end date after it.");
      return;
    }
    setSaving(true);
    setEditError("");
    setActionError("");
    try {
      setRental(await updateRental(rental.id, editDates));
      setEditingDates(false);
    } catch (caught) {
      setEditError(explainError(caught));
    } finally {
      setSaving(false);
    }
  }

  if (loading) return <Spinner />;
  if (error)
    return (
      <section className="rental-page">
        <ErrorBanner message={error} onRetry={() => void load()} />
        <Link to="/my-rentals">Back to my rentals</Link>
      </section>
    );
  if (!rental)
    return (
      <EmptyState
        title="Rental unavailable"
        action={<Link to="/my-rentals">Back to my rentals</Link>}
      />
    );

  const owner = rental.owner_id === user?.id;
  const canEdit = owner && rental.status === "PENDING";
  const canCancel = owner && ["PENDING", "APPROVED"].includes(rental.status);
  const canDelete = owner && deletableStatuses.includes(rental.status);
  return (
    <article className="rental-page rental-detail-page">
      <Link className="back-link" to="/my-rentals">
        ← Back to my rentals
      </Link>
      <header className="rental-detail-header">
        <div>
          <p className="eyebrow">Rental #{rental.id}</p>
          <h1>
            {rental.items.map((item) => item.gear_name).join(", ") ||
              "Rental details"}
          </h1>
        </div>
        <StatusBadge status={rental.status} />
      </header>
      {actionError && <ErrorBanner message={actionError} />}
      <section className="rental-detail-card card">
        <h2>Rental period</h2>
        <p>
          {showDate(rental.start_date)} – {showDate(rental.end_date)}
        </p>
        {rental.is_overdue && (
          <p className="overdue-note">This rental is overdue.</p>
        )}
        <h2>Gear</h2>
        <ul className="rental-item-list">
          {rental.items.map((item) => (
            <li key={item.gear_item_id}>
              <div>
                <strong>{item.gear_name}</strong>
                {item.assigned_user_name && (
                  <span className="muted">
                    Assigned to {item.assigned_user_name}
                  </span>
                )}
              </div>
              <span>{showAmount(item.daily_rate_snapshot)} / day</span>
            </li>
          ))}
        </ul>
        <div className="rental-amounts">
          <p>
            Rental total <strong>{showAmount(rental.total_cost)}</strong>
          </p>
          <p>
            Deposit <strong>{showAmount(rental.total_deposit)}</strong>
          </p>
          {rental.late_fee !== null && rental.late_fee > 0 && (
            <p>
              Late fee <strong>{showAmount(rental.late_fee)}</strong>
            </p>
          )}
        </div>
        {rental.rejection_reason && (
          <div className="rental-note">
            <h3>Rejection reason</h3>
            <p>{rental.rejection_reason}</p>
          </div>
        )}
        {rental.issue_notes && (
          <div className="rental-note">
            <h3>Issue notes</h3>
            <p>{rental.issue_notes}</p>
          </div>
        )}
        {rental.return_notes && (
          <div className="rental-note">
            <h3>Return notes</h3>
            <p>{rental.return_notes}</p>
          </div>
        )}
        {editingDates && (
          <form className="edit-rental-form" onSubmit={saveDates} noValidate>
            <h2>Edit rental dates</h2>
            <div className="rental-date-grid">
              <FormField label="Start date" htmlFor="edit-rental-start">
                <input
                  id="edit-rental-start"
                  type="date"
                  value={editDates.start_date}
                  onChange={(event) =>
                    setEditDates((current) => ({
                      ...current,
                      start_date: event.target.value,
                    }))
                  }
                />
              </FormField>
              <FormField label="End date" htmlFor="edit-rental-end">
                <input
                  id="edit-rental-end"
                  type="date"
                  min={editDates.start_date || undefined}
                  value={editDates.end_date}
                  onChange={(event) =>
                    setEditDates((current) => ({
                      ...current,
                      end_date: event.target.value,
                    }))
                  }
                />
              </FormField>
            </div>
            {editError && (
              <p className="form-error" role="alert">
                {editError}
              </p>
            )}
            <div className="rental-actions">
              <button
                className="btn btn-primary"
                type="submit"
                disabled={saving}
              >
                {saving ? "Saving…" : "Save dates"}
              </button>
              <button
                className="btn btn-ghost"
                type="button"
                onClick={() => {
                  setEditingDates(false);
                  setEditError("");
                }}
                disabled={saving}
              >
                Stop editing
              </button>
            </div>
          </form>
        )}
        {(canEdit || canCancel || canDelete) && !editingDates && (
          <div className="rental-actions">
            {canEdit && (
              <button
                className="btn btn-ghost"
                type="button"
                onClick={() => {
                  setEditDates({
                    start_date: rental.start_date,
                    end_date: rental.end_date,
                  });
                  setEditingDates(true);
                }}
              >
                Edit dates
              </button>
            )}
            {canCancel && (
              <button
                className="btn btn-danger"
                type="button"
                onClick={() => setConfirmAction("cancel")}
              >
                Cancel rental
              </button>
            )}
            {canDelete && (
              <button
                className="btn btn-ghost"
                type="button"
                onClick={() => setConfirmAction("delete")}
              >
                Delete rental
              </button>
            )}
          </div>
        )}
      </section>
      <AdminRentalActions rental={rental} onUpdated={setRental} />
      <ConfirmDialog
        open={confirmAction !== null}
        title={
          confirmAction === "delete"
            ? "Delete this rental?"
            : "Cancel this rental?"
        }
        description={
          confirmAction === "delete"
            ? "This rental will be removed from your rental history. This action cannot be undone."
            : "This rental request will be cancelled. You cannot undo this action."
        }
        confirmLabel={
          confirmAction === "delete" ? "Delete rental" : "Cancel rental"
        }
        busy={saving}
        onConfirm={() => void runAction()}
        onCancel={() => setConfirmAction(null)}
      />
    </article>
  );
}
