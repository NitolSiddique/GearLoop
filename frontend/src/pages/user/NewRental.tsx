import { useCallback, useEffect, useMemo, useState, type FormEvent } from "react"
import { useNavigate, useSearchParams } from "react-router-dom"
import EmptyState from "../../components/EmptyState"
import ErrorBanner from "../../components/ErrorBanner"
import FormField from "../../components/FormField"
import Spinner from "../../components/Spinner"
import StatusBadge from "../../components/StatusBadge"
import { getGear, getGearAvailability, listGear, type GearPage } from "../../services/gear"
import { createRental } from "../../services/rentals"
import { ApiError } from "../../services/client"
import type { BookedRange, GearRead } from "../../types/gear"
import type { FieldError } from "../../types/common"

const SIZE = 100
const showAmount = (value: number) => `$${new Intl.NumberFormat(undefined, { maximumFractionDigits: 2 }).format(value)}`
const dayCount = (start: string, end: string) => Math.round((Date.parse(`${end}T00:00:00Z`) - Date.parse(`${start}T00:00:00Z`)) / 86_400_000)

export default function NewRental() {
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  const requestedGear = Number(searchParams.get("gear"))
  const [gear, setGear] = useState<GearRead[]>([])
  const [selected, setSelected] = useState<number[]>([])
  const [ranges, setRanges] = useState<Record<number, BookedRange[]>>({})
  const [dates, setDates] = useState({ start_date: "", end_date: "" })
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({})
  const [error, setError] = useState("")
  const [availabilityError, setAvailabilityError] = useState("")
  const [loadError, setLoadError] = useState("")
  const [loading, setLoading] = useState(true)
  const [availabilityLoading, setAvailabilityLoading] = useState(false)
  const [submitting, setSubmitting] = useState(false)

  const loadGear = useCallback(async () => {
    setLoading(true); setLoadError("")
    try {
      const page: GearPage = await listGear({ status: "AVAILABLE", page: 1, size: SIZE, sort: "name", order: "asc" })
      const available = page.items.filter(item => item.status === "AVAILABLE")
      if (Number.isInteger(requestedGear) && requestedGear > 0) {
        if (!available.some(item => item.id === requestedGear)) {
          try {
            const requestedItem = await getGear(requestedGear)
            if (requestedItem.status === "AVAILABLE") available.unshift(requestedItem)
            else setLoadError("The gear selected for this request is no longer available. Choose another item to continue.")
          } catch { setLoadError("The selected gear could not be found. Choose an available item to continue.") }
        }
        if (available.some(item => item.id === requestedGear)) setSelected([requestedGear])
      }
      setGear(available)
    } catch (caught) { setLoadError(caught instanceof Error ? caught.message : "We couldn't load available gear.") }
    finally { setLoading(false) }
  }, [requestedGear])

  useEffect(() => { void loadGear() }, [loadGear])

  const loadRanges = useCallback(async () => {
    if (!selected.length) { setRanges({}); setAvailabilityError(""); return }
    setAvailabilityLoading(true)
    setAvailabilityError("")
    try {
      const entries = await Promise.all(selected.map(async id => [id, await getGearAvailability(id)] as const))
      setRanges(Object.fromEntries(entries))
      setError("")
    } catch (caught) { setAvailabilityError(caught instanceof Error ? caught.message : "We couldn't load booked dates.") }
    finally { setAvailabilityLoading(false) }
  }, [selected])

  useEffect(() => { void loadRanges() }, [loadRanges])

  const days = dayCount(dates.start_date, dates.end_date)
  const estimate = useMemo(() => {
    const chosen = gear.filter(item => selected.includes(item.id))
    return { total: chosen.reduce((sum, item) => sum + item.daily_rate * Math.max(days, 0), 0), deposit: chosen.reduce((sum, item) => sum + item.deposit_amount, 0) }
  }, [gear, selected, days])

  function toggleGear(id: number) {
    setSelected(current => current.includes(id) ? current.filter(value => value !== id) : [...current, id])
    setFieldErrors(current => ({ ...current, gear_item_ids: "" }))
  }

  function isBooked(itemId: number): boolean {
    if (!dates.start_date || !dates.end_date) return false
    return (ranges[itemId] ?? []).some(range => dates.start_date <= range.end_date && dates.end_date >= range.start_date)
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setError("")
    if (availabilityError) return
    const nextErrors: Record<string, string> = {}
    if (!selected.length) nextErrors.gear_item_ids = "Choose at least one available item."
    if (!dates.start_date) nextErrors.start_date = "Choose a start date."
    if (!dates.end_date) nextErrors.end_date = "Choose an end date."
    else if (dates.start_date && dates.end_date <= dates.start_date) nextErrors.end_date = "The end date must be after the start date."
    if (days > 0 && selected.some(isBooked)) nextErrors.dates = "One or more selected items are already booked for those dates."
    setFieldErrors(nextErrors)
    if (Object.values(nextErrors).some(Boolean)) return
    setSubmitting(true)
    try {
      const created = await createRental({ gear_item_ids: selected, start_date: dates.start_date, end_date: dates.end_date })
      navigate(`/rentals/${created.id}`, { replace: true })
    } catch (caught) {
      if (caught instanceof ApiError) {
        setError(caught.status === 409 ? `Those dates conflict with an existing booking. ${caught.detail}` : caught.detail)
        const mapped: Record<string, string> = {}
        for (const issue of caught.fieldErrors as FieldError[]) mapped[issue.field] = issue.message
        setFieldErrors(mapped)
      } else setError(caught instanceof Error ? caught.message : "We couldn't submit your request.")
    } finally { setSubmitting(false) }
  }

  if (loading) return <Spinner />
  return <section className="rental-page">
    <header className="rental-page-header"><p className="eyebrow">Rental request</p><h1>Choose gear and dates</h1><p className="muted">The estimate is for planning. The server confirms the final price and availability.</p></header>
    {loadError && <ErrorBanner message={loadError} onRetry={() => void loadGear()} />}
    {!gear.length && !loadError ? <EmptyState title="No available gear" description="There is no gear available to request right now." /> : <form className="rental-form card" onSubmit={submit} noValidate>
      <fieldset className="gear-picker"><legend>Choose one or more available items</legend>{gear.map(item => <label className={`gear-option${selected.includes(item.id) ? " selected" : ""}`} key={item.id}>
        <input type="checkbox" checked={selected.includes(item.id)} onChange={() => toggleGear(item.id)} />
        <span className="gear-option-main"><strong>{item.name}</strong><span className="muted">{item.category_name} · {showAmount(item.daily_rate)} / day</span></span><StatusBadge status={item.status} />
      </label>)}{fieldErrors.gear_item_ids && <small className="form-error">{fieldErrors.gear_item_ids}</small>}</fieldset>
      <div className="rental-date-grid">
        <FormField label="Start date" htmlFor="rental-start" error={fieldErrors.start_date}><input id="rental-start" type="date" value={dates.start_date} onChange={event => { setDates(current => ({ ...current, start_date: event.target.value })); setFieldErrors(current => ({ ...current, dates: "" })) }} aria-invalid={Boolean(fieldErrors.start_date)} /></FormField>
        <FormField label="End date" htmlFor="rental-end" error={fieldErrors.end_date}><input id="rental-end" type="date" min={dates.start_date || undefined} value={dates.end_date} onChange={event => { setDates(current => ({ ...current, end_date: event.target.value })); setFieldErrors(current => ({ ...current, dates: "" })) }} aria-invalid={Boolean(fieldErrors.end_date)} /></FormField>
      </div>
      {availabilityLoading && <p className="muted" role="status">Checking booked dates…</p>}
      {availabilityError && <ErrorBanner message={availabilityError} onRetry={() => void loadRanges()} />}
      {fieldErrors.dates && <p className="form-error" role="alert">{fieldErrors.dates}</p>}
      {error && <ErrorBanner message={error} />}
      <aside className="rental-estimate" aria-live="polite"><h2>Estimated total</h2><p>{days > 0 ? `${days} ${days === 1 ? "day" : "days"}` : "Choose a valid date range"}</p><p><strong>{showAmount(estimate.total)}</strong> estimated rental cost</p><p>{showAmount(estimate.deposit)} refundable deposit</p></aside>
      <div className="rental-form-actions"><button className="btn btn-primary" type="submit" disabled={submitting || loading || availabilityLoading || Boolean(availabilityError)}>{submitting ? "Sending request…" : "Submit rental request"}</button></div>
    </form>}
  </section>
}
