import { useCallback, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import DataTable from "../../components/DataTable";
import EmptyState from "../../components/EmptyState";
import ErrorBanner from "../../components/ErrorBanner";
import Spinner from "../../components/Spinner";
import { getAdminUser } from "../../services/admin";
import type { AdminUserDetail } from "../../types/admin";
export default function AdminUserDetail() {
  const id = Number(useParams().id);
  const [data, setData] = useState<AdminUserDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      setData(await getAdminUser(id));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Couldn't load user.");
    } finally {
      setLoading(false);
    }
  }, [id]);
  useEffect(() => {
    void load();
  }, [load]);
  return (
    <section className="admin-page">
      <Link to="/admin/users">← Users</Link>
      {error && <ErrorBanner message={error} onRetry={() => void load()} />}
      {loading ? (
        <Spinner />
      ) : data ? (
        <>
          <h1>{data.full_name}</h1>
          <section className="card">
            <p>
              {data.email} · {data.phone ?? "No phone"}
            </p>
            <p>
              Role: {data.role} · {data.is_banned ? "Banned" : "Active"}
            </p>
            {data.is_banned && (
              <p>
                Ban reason: {data.ban_reason ?? "—"} ·{" "}
                {data.banned_at
                  ? new Date(data.banned_at).toLocaleString()
                  : ""}
              </p>
            )}
            <p>
              Joined {new Date(data.created_at).toLocaleString()} · Last login{" "}
              {data.last_login_at
                ? new Date(data.last_login_at).toLocaleString()
                : "Never"}
            </p>
            <p>
              {data.rental_count} rentals · {data.sessions.length} active
              sessions
            </p>
          </section>
          <h2>Rentals</h2>
          <DataTable
            rows={data.rentals}
            rowKey={(r) => r.id}
            columns={[
              {
                key: "id",
                heading: "Rental",
                render: (r) => <Link to={`/rentals/${r.id}`}>#{r.id}</Link>,
              },
              { key: "status", heading: "Status", render: (r) => r.status },
              {
                key: "dates",
                heading: "Dates",
                render: (r) => `${r.start_date} – ${r.end_date}`,
              },
            ]}
          />
          <h2>Groups</h2>
          <DataTable
            rows={data.groups}
            rowKey={(g) => g.id}
            columns={[
              { key: "name", heading: "Group", render: (g) => g.name },
              { key: "owner", heading: "Owner ID", render: (g) => g.owner_id },
            ]}
          />
          <h2>Active sessions</h2>
          <DataTable
            rows={data.sessions}
            rowKey={(s) => s.id}
            columns={[
              { key: "device", heading: "Device", render: (s) => s.user_agent },
              { key: "ip", heading: "IP", render: (s) => s.ip },
              {
                key: "last",
                heading: "Last used",
                render: (s) => new Date(s.last_used_at).toLocaleString(),
              },
            ]}
          />
          <h2>Recent activity</h2>
          <DataTable
            rows={data.recent_activity}
            rowKey={(a) => a.id}
            columns={[
              {
                key: "time",
                heading: "Time",
                render: (a) => new Date(a.created_at).toLocaleString(),
              },
              { key: "action", heading: "Action", render: (a) => a.action },
              {
                key: "entity",
                heading: "Entity",
                render: (a) => `${a.entity_type ?? ""} ${a.entity_id ?? ""}`,
              },
              {
                key: "success",
                heading: "Result",
                render: (a) => (a.success ? "Success" : "Failed"),
              },
            ]}
          />
        </>
      ) : (
        <EmptyState title="User unavailable" />
      )}
    </section>
  );
}
