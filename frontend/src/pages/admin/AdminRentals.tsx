import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import ConfirmDialog from "../../components/ConfirmDialog";
import DataTable from "../../components/DataTable";
import EmptyState from "../../components/EmptyState";
import ErrorBanner from "../../components/ErrorBanner";
import Pagination from "../../components/Pagination";
import Spinner from "../../components/Spinner";
import {
  bulkDeleteAdminRentals,
  deleteAdminRental,
  downloadAdminCsv,
  listAdminRentals,
} from "../../services/admin";
import type { BulkResult } from "../../types/admin";
import type { PageResult } from "../../types/common";
import type { RentalRead, RentalStatus } from "../../types/rental";
const SIZE = 20;
export default function AdminRentals() {
  const [rows, setRows] = useState<PageResult<RentalRead> | null>(null);
  const [q, setQ] = useState("");
  const [status, setStatus] = useState("");
  const [startFrom, setStartFrom] = useState("");
  const [endTo, setEndTo] = useState("");
  const [owner, setOwner] = useState("");
  const [group, setGroup] = useState("");
  const [overdue, setOverdue] = useState(false);
  const [page, setPage] = useState(1);
  const [selected, setSelected] = useState<number[]>([]);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [summary, setSummary] = useState("");
  const [confirm, setConfirm] = useState(false);
  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      setRows(
        await listAdminRentals({
          q: q || undefined,
          status: (status as RentalStatus) || undefined,
          start_from: startFrom || undefined,
          end_to: endTo || undefined,
          owner_id: owner ? Number(owner) : undefined,
          group_id: group ? Number(group) : undefined,
          page,
          size: SIZE,
        }),
      );
    } catch (e) {
      setError(e instanceof Error ? e.message : "Couldn't load rentals.");
    } finally {
      setLoading(false);
    }
  }, [q, status, startFrom, endTo, owner, group, page]);
  useEffect(() => {
    void load();
  }, [load]);
  async function remove() {
    setBusy(true);
    setError("");
    try {
      const result: BulkResult =
        selected.length === 1
          ? await deleteAdminRental(selected[0])
          : await bulkDeleteAdminRentals({ ids: selected });
      // Keep partial success visible so skipped records can be reviewed.
      setSummary(
        `${result.applied.length} applied, ${result.skipped.length} skipped${result.skipped.length ? `: ${result.skipped.map((s) => `#${s.id} ${s.reason}`).join("; ")}` : ""}`,
      );
      setSelected([]);
      setConfirm(false);
      await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Delete failed.");
    } finally {
      setBusy(false);
    }
  }
  const visible = rows?.items.filter((r) => !overdue || r.is_overdue) ?? [];
  const cols = [
    {
      key: "select",
      heading: "Select",
      render: (r: RentalRead) => (
        <input
          type="checkbox"
          aria-label={`Select rental ${r.id}`}
          checked={selected.includes(r.id)}
          onChange={(e) =>
            setSelected((s) =>
              e.target.checked ? [...s, r.id] : s.filter((id) => id !== r.id),
            )
          }
        />
      ),
    },
    {
      key: "id",
      heading: "Rental",
      render: (r: RentalRead) => <Link to={`/rentals/${r.id}`}>#{r.id}</Link>,
    },
    {
      key: "owner",
      heading: "Owner",
      render: (r: RentalRead) => r.owner_name ?? `User ${r.owner_id}`,
    },
    {
      key: "status",
      heading: "Status",
      render: (r: RentalRead) => (
        <>
          {r.status}
          {r.is_overdue && <strong className="overdue-note"> · Overdue</strong>}
        </>
      ),
    },
    {
      key: "dates",
      heading: "Period",
      render: (r: RentalRead) => `${r.start_date} – ${r.end_date}`,
    },
    {
      key: "actions",
      heading: "Actions",
      render: (r: RentalRead) => (
        <Link className="btn btn-ghost" to={`/rentals/${r.id}`}>
          Review
        </Link>
      ),
    },
  ];
  return (
    <section className="admin-page">
      <h1>Rental moderation</h1>
      {error && <ErrorBanner message={error} onRetry={() => void load()} />}
      {summary && (
        <p className="success-message" role="status">
          {summary}
        </p>
      )}
      <button
        className="btn btn-ghost"
        type="button"
        onClick={() =>
          void downloadAdminCsv("rentals", {
            q: q || undefined,
            status: status || undefined,
            start_from: startFrom || undefined,
            end_to: endTo || undefined,
            owner_id: owner ? Number(owner) : undefined,
            group_id: group ? Number(group) : undefined,
          })
        }
      >
        Export CSV
      </button>
      <div className="admin-filters">
        <label>
          Search
          <input
            value={q}
            onChange={(e) => {
              setPage(1);
              setQ(e.target.value);
            }}
            placeholder="Rental or owner"
          />
        </label>
        <label>
          Status
          <select
            value={status}
            onChange={(e) => {
              setPage(1);
              setStatus(e.target.value);
            }}
          >
            <option value="">All statuses</option>
            {[
              "PENDING",
              "APPROVED",
              "REJECTED",
              "ISSUED",
              "RETURNED",
              "CANCELLED",
            ].map((s) => (
              <option key={s}>{s}</option>
            ))}
          </select>
        </label>
        <label>
          Start from
          <input
            type="date"
            value={startFrom}
            onChange={(e) => {
              setPage(1);
              setStartFrom(e.target.value);
            }}
          />
        </label>
        <label>
          End by
          <input
            type="date"
            value={endTo}
            onChange={(e) => {
              setPage(1);
              setEndTo(e.target.value);
            }}
          />
        </label>
        <label>
          Owner ID
          <input
            type="number"
            min="1"
            value={owner}
            onChange={(e) => {
              setPage(1);
              setOwner(e.target.value);
            }}
          />
        </label>
        <label>
          Group ID
          <input
            type="number"
            min="1"
            value={group}
            onChange={(e) => {
              setPage(1);
              setGroup(e.target.value);
            }}
          />
        </label>
        <label className="check-label">
          <input
            type="checkbox"
            checked={overdue}
            onChange={(e) => setOverdue(e.target.checked)}
          />{" "}
          Overdue only
        </label>
      </div>
      <button
        className="btn btn-danger"
        disabled={!selected.length || busy}
        onClick={() => setConfirm(true)}
      >
        Delete selected ({selected.length})
      </button>
      {loading ? (
        <Spinner />
      ) : (
        rows && visible.length > 0 ? (
          <>
            <DataTable columns={cols} rows={visible} rowKey={(r) => r.id} />
            <Pagination
              page={rows.page}
              size={rows.size}
              total={rows.total}
              onPageChange={setPage}
            />
          </>
        ) : rows ? (
          <EmptyState
            title={overdue ? "No overdue rentals on this page" : "No rentals"}
            description={
              overdue
                ? "The overdue shortcut filters only the rentals on the loaded page."
                : "No rentals match these filters."
            }
          />
        ) : null
      )}
      <ConfirmDialog
        open={confirm}
        title="Delete selected rentals?"
        description={`${selected.length} selected rental(s) will be deleted where allowed.`}
        confirmLabel="Delete rentals"
        busy={busy}
        onConfirm={() => void remove()}
        onCancel={() => setConfirm(false)}
      />
    </section>
  );
}
