import { useCallback, useEffect, useState } from "react";
import ErrorBanner from "../../components/ErrorBanner";
import Spinner from "../../components/Spinner";
import { getAdminStats } from "../../services/admin";
import type { Stats } from "../../types/admin";
export default function AdminOverview() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      setStats(await getAdminStats());
    } catch (e) {
      setError(e instanceof Error ? e.message : "Couldn't load admin stats.");
    } finally {
      setLoading(false);
    }
  }, []);
  useEffect(() => {
    void load();
  }, [load]);
  return (
    <section className="admin-page">
      <h1>Admin overview</h1>
      {error && <ErrorBanner message={error} onRetry={() => void load()} />}
      {loading ? (
        <Spinner />
      ) : (
        stats && (
          <div className="admin-cards">
            {[
              ["Users", stats.total_users],
              ["Banned users", stats.banned_users],
              ["Records", stats.total_records],
              ["Groups", stats.total_groups],
              ["New users · 7 days", stats.new_users_7d],
              ["New records · 7 days", stats.new_records_7d],
              ["New groups · 7 days", stats.new_groups_7d],
              ["Active sessions", stats.active_sessions],
              ["Failed logins · 24 hours", stats.failed_logins_24h],
              ...Object.entries(stats.records_by_status).map(
                ([key, value]) =>
                  [`Records · ${key}`, value] as [string, number],
              ),
            ].map(([label, value]) => (
              <article className="card admin-stat" key={label}>
                <span>{label}</span>
                <strong>{value}</strong>
              </article>
            ))}
          </div>
        )
      )}
    </section>
  );
}
