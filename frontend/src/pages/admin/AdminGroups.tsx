import { useCallback, useEffect, useState } from "react";
import ConfirmDialog from "../../components/ConfirmDialog";
import DataTable from "../../components/DataTable";
import EmptyState from "../../components/EmptyState";
import ErrorBanner from "../../components/ErrorBanner";
import Pagination from "../../components/Pagination";
import Spinner from "../../components/Spinner";
import {
  bulkDeleteAdminGroups,
  deleteAdminGroup,
  listAdminGroups,
} from "../../services/admin";
import type { AdminGroupRead, BulkResult } from "../../types/admin";
import type { PageResult } from "../../types/common";
const SIZE = 20;
export default function AdminGroups() {
  const [rows, setRows] = useState<PageResult<AdminGroupRead> | null>(null);
  const [q, setQ] = useState("");
  const [owner, setOwner] = useState("");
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
        await listAdminGroups({
          q: q || undefined,
          owner_id: owner ? Number(owner) : undefined,
          page,
          size: SIZE,
        }),
      );
    } catch (e) {
      setError(e instanceof Error ? e.message : "Couldn't load groups.");
    } finally {
      setLoading(false);
    }
  }, [q, owner, page]);
  useEffect(() => {
    void load();
  }, [load]);
  async function remove() {
    setBusy(true);
    setError("");
    try {
      const result: BulkResult =
        selected.length === 1
          ? await deleteAdminGroup(selected[0])
          : await bulkDeleteAdminGroups({ ids: selected });
      // Keep partial success visible so skipped groups can be reviewed.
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
  const columns = [
    {
      key: "select",
      heading: "Select",
      render: (g: AdminGroupRead) => (
        <input
          type="checkbox"
          aria-label={`Select ${g.name}`}
          checked={selected.includes(g.id)}
          onChange={(e) =>
            setSelected((s) =>
              e.target.checked ? [...s, g.id] : s.filter((id) => id !== g.id),
            )
          }
        />
      ),
    },
    {
      key: "name",
      heading: "Group",
      render: (g: AdminGroupRead) => (
        <>
          <strong>{g.name}</strong>
          <br />
          {g.description ?? ""}
        </>
      ),
    },
    {
      key: "owner",
      heading: "Owner",
      render: (g: AdminGroupRead) =>
        g.owner_name ?? g.owner_email ?? `User ${g.owner_id}`,
    },
    {
      key: "members",
      heading: "Members",
      render: (g: AdminGroupRead) => g.member_count,
    },
    {
      key: "rentals",
      heading: "Rentals",
      render: (g: AdminGroupRead) => g.rental_count,
    },
    {
      key: "created",
      heading: "Created",
      render: (g: AdminGroupRead) =>
        new Date(g.created_at).toLocaleDateString(),
    },
  ];
  return (
    <section className="admin-page">
      <h1>Group moderation</h1>
      {error && <ErrorBanner message={error} onRetry={() => void load()} />}
      {summary && (
        <p className="success-message" role="status">
          {summary}
        </p>
      )}
      <div className="admin-filters">
        <label>
          Search groups
          <input
            value={q}
            onChange={(e) => {
              setPage(1);
              setQ(e.target.value);
            }}
            placeholder="Group name"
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
      </div>
      <p>
        <button
          className="btn btn-danger"
          disabled={!selected.length || busy}
          onClick={() => setConfirm(true)}
        >
          Delete selected ({selected.length})
        </button>
      </p>
      {loading ? (
        <Spinner />
      ) : (
        rows && rows.items.length > 0 ? (
          <>
            <DataTable
              rows={rows.items}
              rowKey={(g) => g.id}
              columns={columns}
            />
            <Pagination
              page={rows.page}
              size={rows.size}
              total={rows.total}
              onPageChange={setPage}
            />
          </>
        ) : rows ? (
          <EmptyState
            title="No groups found"
            description="No groups match these filters."
          />
        ) : null
      )}
      <ConfirmDialog
        open={confirm}
        title="Delete selected groups?"
        description={`${selected.length} selected group(s) will be deleted where allowed.`}
        confirmLabel="Delete groups"
        busy={busy}
        onConfirm={() => void remove()}
        onCancel={() => setConfirm(false)}
      />
    </section>
  );
}
