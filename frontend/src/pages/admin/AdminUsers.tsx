import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../../auth/AuthContext";
import DataTable from "../../components/DataTable";
import EmptyState from "../../components/EmptyState";
import ErrorBanner from "../../components/ErrorBanner";
import Pagination from "../../components/Pagination";
import ReasonDialog from "../../components/ReasonDialog";
import Spinner from "../../components/Spinner";
import {
  banUser,
  bulkBanUsers,
  bulkUnbanUsers,
  changeUserRole,
  downloadAdminCsv,
  listAdminUsers,
  revokeUserSessions,
  unbanUser,
} from "../../services/admin";
import type { AdminUserRead, BulkResult } from "../../types/admin";
import type { PageResult } from "../../types/common";
import type { UserRole } from "../../types/user";
const SIZE = 20;
export default function AdminUsers() {
  const { user } = useAuth();
  const [rows, setRows] = useState<PageResult<AdminUserRead> | null>(null);
  const [q, setQ] = useState("");
  const [role, setRole] = useState("");
  const [status, setStatus] = useState("");
  const [sort, setSort] = useState<"created_at" | "full_name" | "email">(
    "created_at",
  );
  const [page, setPage] = useState(1);
  const [selected, setSelected] = useState<number[]>([]);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [summary, setSummary] = useState("");
  const [banTarget, setBanTarget] = useState<number | null>(null);
  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      setRows(
        await listAdminUsers({
          q: q || undefined,
          role: (role as UserRole) || undefined,
          status: (status as "active" | "banned") || undefined,
          sort,
          order: "desc",
          page,
          size: SIZE,
        }),
      );
    } catch (e) {
      setError(e instanceof Error ? e.message : "Couldn't load users.");
    } finally {
      setLoading(false);
    }
  }, [q, role, status, sort, page]);
  useEffect(() => {
    void load();
  }, [load]);
  async function act(action: () => Promise<unknown>) {
    setBusy(true);
    setError("");
    try {
      await action();
      setBanTarget(null);
      await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Action failed.");
    } finally {
      setBusy(false);
    }
  }
  async function bulk(ban: boolean, reason?: string) {
    setBusy(true);
    setError("");
    try {
      const result: BulkResult = ban
        ? await bulkBanUsers({ ids: selected, reason: reason ?? "" })
        : await bulkUnbanUsers({ ids: selected });
      // The API reports successful IDs and skipped IDs with reasons separately.
      setSummary(
        `${result.applied.length} applied, ${result.skipped.length} skipped${result.skipped.length ? `: ${result.skipped.map((x) => `#${x.id} ${x.reason}`).join("; ")}` : ""}`,
      );
      setSelected([]);
      setBanTarget(null);
      await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Bulk action failed.");
    } finally {
      setBusy(false);
    }
  }
  const columns = [
    {
      key: "select",
      heading: "Select",
      render: (r: AdminUserRead) => (
        <input
          aria-label={`Select ${r.email}`}
          type="checkbox"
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
      key: "name",
      heading: "User",
      render: (r: AdminUserRead) => (
        <Link to={`/admin/users/${r.id}`}>
          {r.full_name}
          <br />
          {r.email}
        </Link>
      ),
    },
    {
      key: "role",
      heading: "Role",
      // Protect the current admin account from changing its own privilege.
      render: (r: AdminUserRead) => (
        <select
          aria-label={`Role for ${r.email}`}
          value={r.role}
          disabled={r.id === user?.id || busy}
          onChange={(e) =>
            void act(() => changeUserRole(r.id, e.target.value as UserRole))
          }
        >
          <option value="USER">USER</option>
          <option value="ADMIN">ADMIN</option>
        </select>
      ),
    },
    {
      key: "status",
      heading: "Status",
      render: (r: AdminUserRead) =>
        r.is_banned ? `Banned · ${r.ban_reason ?? ""}` : "Active",
    },
    {
      key: "actions",
      heading: "Actions",
      render: (r: AdminUserRead) => (
        <div className="admin-actions">
          {r.is_banned ? (
            <button
              className="btn btn-ghost"
              disabled={busy}
              onClick={() => void act(() => unbanUser(r.id))}
            >
              Unban
            </button>
          ) : (
            // The server also prevents admins from banning themselves or peers.
            <button
              className="btn btn-danger"
              disabled={busy || r.role === "ADMIN" || r.id === user?.id}
              onClick={() => setBanTarget(r.id)}
            >
              Ban
            </button>
          )}
          <button
            className="btn btn-ghost"
            disabled={busy}
            onClick={() => void act(() => revokeUserSessions(r.id))}
          >
            Revoke sessions
          </button>
        </div>
      ),
    },
  ];
  return (
    <section className="admin-page">
      <h1>Users</h1>
      {error && <ErrorBanner message={error} onRetry={() => void load()} />}
      {summary && (
        <p className="success-message" role="status">
          {summary}
        </p>
      )}
      <button
        className="btn btn-ghost"
        type="button"
        disabled={busy}
        onClick={() =>
          void downloadAdminCsv("users", {
            q: q || undefined,
            role: role || undefined,
            status: status || undefined,
            sort,
            order: "desc",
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
            placeholder="Name or email"
          />
        </label>
        <label>
          Role
          <select
            value={role}
            onChange={(e) => {
              setPage(1);
              setRole(e.target.value);
            }}
          >
            <option value="">All roles</option>
            <option>USER</option>
            <option>ADMIN</option>
          </select>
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
            <option value="active">Active</option>
            <option value="banned">Banned</option>
          </select>
        </label>
        <label>
          Sort
          <select
            value={sort}
            onChange={(e) => setSort(e.target.value as typeof sort)}
          >
            <option value="created_at">Created</option>
            <option value="full_name">Name</option>
            <option value="email">Email</option>
          </select>
        </label>
      </div>
      <div className="admin-actions">
        <button
          className="btn btn-danger"
          disabled={!selected.length || busy}
          onClick={() => setBanTarget(-1)}
        >
          Bulk ban
        </button>
        <button
          className="btn btn-ghost"
          disabled={!selected.length || busy}
          onClick={() => void bulk(false)}
        >
          Bulk unban
        </button>
      </div>
      {loading ? (
        <Spinner />
      ) : (
        rows && rows.items.length > 0 ? (
          <>
            <DataTable
              columns={columns}
              rows={rows.items}
              rowKey={(r) => r.id}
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
            title="No users found"
            description="No users match these filters."
          />
        ) : null
      )}
      <ReasonDialog
        open={banTarget !== null}
        title="Ban user"
        description="Enter the reason for this ban."
        confirmLabel={banTarget === -1 ? "Ban selected" : "Ban user"}
        busy={busy}
        onConfirm={(reason) =>
          void (banTarget === -1
            ? bulk(true, reason)
            : banTarget !== null && act(() => banUser(banTarget, reason)))
        }
        onCancel={() => setBanTarget(null)}
      />
    </section>
  );
}
