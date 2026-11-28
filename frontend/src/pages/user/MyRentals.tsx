import { useCallback, useEffect, useState } from "react"
import { Link } from "react-router-dom"
import EmptyState from "../../components/EmptyState"
import ErrorBanner from "../../components/ErrorBanner"
import Pagination from "../../components/Pagination"
import Spinner from "../../components/Spinner"
import StatusBadge from "../../components/StatusBadge"
import { listMyRentals } from "../../services/rentals"
import type { PageResult } from "../../types/common"
import type { RentalRead, RentalStatus } from "../../types/rental"

const PAGE_SIZE = 10
const statuses: Array<RentalStatus | "ALL"> = ["ALL", "PENDING", "APPROVED", "REJECTED", "ISSUED", "RETURNED", "CANCELLED"]
const showAmount = (value: number) => `$${new Intl.NumberFormat(undefined, { maximumFractionDigits: 2 }).format(value)}`
const showDate = (value: string) => new Date(`${value}T00:00:00`).toLocaleDateString()

export default function MyRentals() {
  const [status, setStatus] = useState<RentalStatus | "ALL">("ALL")
  const [page, setPage] = useState(1)
  const [result, setResult] = useState<PageResult<RentalRead> | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")

  const load = useCallback(async () => {
    setLoading(true); setError("")
    try {
      const data = await listMyRentals({ status: status === "ALL" ? undefined : status, page, size: PAGE_SIZE })
      setResult(data)
    } catch (caught) { setError(caught instanceof Error ? caught.message : "We couldn't load your rentals.") }
    finally { setLoading(false) }
  }, [page, status])

  useEffect(() => { void load() }, [load])

  function changeStatus(next: RentalStatus | "ALL") { setStatus(next); setPage(1) }

  return <section className="rental-page">
    <header className="rental-page-header rental-list-header"><div><p className="eyebrow">Your account</p><h1>My rentals</h1><p className="muted">Track requests and manage your rental bookings.</p></div><Link className="btn btn-primary" to="/rentals/new">Request gear</Link></header>
    <FormStatus value={status} onChange={changeStatus} />
    {error && <ErrorBanner message={error} onRetry={() => void load()} />}
    {loading ? <Spinner /> : result && (result.items.length ? <>
      <div className="rental-list">{result.items.map(rental => <article className="rental-list-card" key={rental.id}>
        <div className="rental-list-card-heading"><div><p className="muted">Rental #{rental.id}</p><h2>{rental.items.map(item => item.gear_name).join(", ") || "Rental request"}</h2></div><StatusBadge status={rental.status} /></div>
        <p>{showDate(rental.start_date)} – {showDate(rental.end_date)}{rental.is_overdue && <strong className="overdue-note"> · Overdue</strong>}</p>
        <p className="rental-total">Total {showAmount(rental.total_cost)} <span className="muted">· Deposit {showAmount(rental.total_deposit)}</span></p>
        <Link className="btn btn-ghost" to={`/rentals/${rental.id}`}>View rental</Link>
      </article>)}</div>
      <Pagination page={result.page} size={result.size} total={result.total} onPageChange={setPage} ariaLabel="My rental pages" />
    </> : <EmptyState title="No rentals here yet" description={status === "ALL" ? "Browse the catalog to request gear for your next plan." : `You don't have any ${status.toLowerCase()} rentals.`} action={status === "ALL" ? <Link className="btn btn-primary" to="/">Browse gear</Link> : undefined} />)}
  </section>
}

function FormStatus({ value, onChange }: { value: RentalStatus | "ALL"; onChange: (status: RentalStatus | "ALL") => void }) {
  return <div className="rental-status-filter"><label htmlFor="rental-status">Filter by status</label><select id="rental-status" value={value} onChange={event => onChange(event.target.value as RentalStatus | "ALL")}>{statuses.map(status => <option key={status} value={status}>{status === "ALL" ? "All rentals" : status[0] + status.slice(1).toLowerCase()}</option>)}</select></div>
}
