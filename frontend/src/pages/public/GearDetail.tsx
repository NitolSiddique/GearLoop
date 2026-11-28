import { useCallback, useEffect, useState } from "react"
import { Link, useNavigate, useParams } from "react-router-dom"
import { useAuth } from "../../auth/AuthContext"
import ErrorBanner from "../../components/ErrorBanner"
import Spinner from "../../components/Spinner"
import StatusBadge from "../../components/StatusBadge"
import { getGear, getGearAvailability } from "../../services/gear"
import type { BookedRange, GearRead } from "../../types/gear"
import { GEAR_FALLBACK_IMAGE, getGearImage } from "../../utils/gearImages"

const money = (amount: number) => `$${new Intl.NumberFormat(undefined, { maximumFractionDigits: 2 }).format(amount)}`
const date = (value: string) => new Date(`${value}T00:00:00`).toLocaleDateString()

export default function GearDetail() {
  const { id: rawId } = useParams()
  const id = Number(rawId)
  const navigate = useNavigate()
  const { status } = useAuth()
  const [gear, setGear] = useState<GearRead | null>(null)
  const [booked, setBooked] = useState<BookedRange[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")

  const load = useCallback(async () => {
    if (!Number.isInteger(id) || id < 1) { setError("That gear item could not be found."); setLoading(false); return }
    setLoading(true); setError("")
    try {
      const [item, ranges] = await Promise.all([getGear(id), getGearAvailability(id)])
      setGear(item); setBooked(ranges)
    } catch (caught) { setError(caught instanceof Error ? caught.message : "We couldn't load this gear item.") }
    finally { setLoading(false) }
  }, [id])

  useEffect(() => { void load() }, [load])

  function requestRental() {
    navigate(status === "authenticated" ? `/rentals/new?gear=${id}` : "/login")
  }

  if (loading) return <Spinner />
  if (error) return <div className="detail-page"><ErrorBanner message={error} onRetry={() => void load()} /><Link to="/">Back to catalog</Link></div>
  if (!gear) return null

  return <article className="gear-detail card">
    <Link to="/" className="back-link">← Back to catalog</Link>
    <div className="detail-layout">
      <div className="detail-image">
        <img
          src={getGearImage({
            name: gear.name,
            category: gear.category_name,
            image_url: gear.image_url,
          })}
          alt={gear.name}
          onError={(e) => {
            e.currentTarget.onerror = null
            e.currentTarget.src = GEAR_FALLBACK_IMAGE
          }}
        />
      </div>
      <div className="detail-copy"><p className="eyebrow">{gear.category_name}</p><h1>{gear.name}</h1><StatusBadge status={gear.status} />
        {gear.size_model && <p><strong>Size / model:</strong> {gear.size_model}</p>}
        <p><strong>Condition:</strong> {gear.condition}</p>
        {gear.description && <p className="detail-description">{gear.description}</p>}
        <div className="detail-pricing"><p><strong>{money(gear.daily_rate)}</strong> per day</p><p>Refundable deposit: <strong>{money(gear.deposit_amount)}</strong></p></div>
        <button className="btn btn-primary" type="button" onClick={requestRental} disabled={status === "loading" || gear.status !== "AVAILABLE"}>Request rental</button>
        {status === "loading" && <p className="muted">Checking your session…</p>}
      </div>
    </div>
    <section className="booked-dates"><h2>Already booked</h2>{booked.length ? <ul>{booked.map(range => <li key={`${range.start_date}-${range.end_date}`}>{date(range.start_date)} – {date(range.end_date)}</li>)}</ul> : <p className="muted">No booked dates at the moment.</p>}</section>
  </article>
}
