import { useCallback, useEffect, useState, type FormEvent } from "react"
import { Link } from "react-router-dom"
import EmptyState from "../../components/EmptyState"
import ErrorBanner from "../../components/ErrorBanner"
import FormField from "../../components/FormField"
import Pagination from "../../components/Pagination"
import Spinner from "../../components/Spinner"
import StatusBadge from "../../components/StatusBadge"
import { listCategories } from "../../services/categories"
import { listGear, type GearFilters, type GearPage } from "../../services/gear"
import type { Category, GearRead } from "../../types/gear"

const PAGE_SIZE = 12
const money = (amount: number) => new Intl.NumberFormat(undefined, { maximumFractionDigits: 2 }).format(amount)

export default function Catalog() {
  const [categories, setCategories] = useState<Category[]>([])
  const [results, setResults] = useState<GearPage | null>(null)
  const [filters, setFilters] = useState<GearFilters>({ sort: "name", order: "asc", page: 1, size: PAGE_SIZE })
  const [form, setForm] = useState({ q: "", category_id: "", min_price: "", max_price: "", available_from: "", available_to: "", sort: "name", order: "asc" })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")
  const [dateError, setDateError] = useState("")

  const load = useCallback(async (next: GearFilters) => {
    setLoading(true); setError("")
    try {
      const [gear, categoryList] = await Promise.all([listGear(next), listCategories()])
      setResults(gear); setCategories(categoryList)
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "We couldn't load the catalog.")
    } finally { setLoading(false) }
  }, [])

  useEffect(() => { void load(filters) }, [filters, load])

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const hasFrom = Boolean(form.available_from), hasTo = Boolean(form.available_to)
    if (hasFrom !== hasTo) { setDateError("Enter both availability dates, or leave both blank."); return }
    if (hasFrom && form.available_to < form.available_from) { setDateError("The end date must be on or after the start date."); return }
    setDateError("")
    const next: GearFilters = { page: 1, size: PAGE_SIZE, sort: form.sort as GearFilters["sort"], order: form.order as GearFilters["order"] }
    if (form.q.trim()) next.q = form.q.trim()
    if (form.category_id) next.category_id = Number(form.category_id)
    if (form.min_price !== "") next.min_price = Number(form.min_price)
    if (form.max_price !== "") next.max_price = Number(form.max_price)
    if (hasFrom && hasTo) { next.available_from = form.available_from; next.available_to = form.available_to }
    setFilters(next)
  }

  function setPage(page: number) { setFilters(current => ({ ...current, page })) }

  return <div className="catalog-page">
    <header className="catalog-intro"><p className="eyebrow">GearLoop rentals</p><h1>Find gear for your next plan</h1><p className="muted">Browse equipment, compare daily rates, and check when it is booked.</p></header>
    <form className="catalog-filters card" onSubmit={submit}>
      <FormField label="Search gear" htmlFor="catalog-search"><input id="catalog-search" value={form.q} onChange={e => setForm({ ...form, q: e.target.value })} placeholder="Try a tent or camera" maxLength={100} /></FormField>
      <FormField label="Category" htmlFor="catalog-category"><select id="catalog-category" value={form.category_id} onChange={e => setForm({ ...form, category_id: e.target.value })}><option value="">All categories</option>{categories.filter(category => category.is_active).map(category => <option key={category.id} value={category.id}>{category.name}</option>)}</select></FormField>
      <FormField label="Minimum daily rate" htmlFor="catalog-min"><input id="catalog-min" type="number" min="0" step="0.01" value={form.min_price} onChange={e => setForm({ ...form, min_price: e.target.value })} /></FormField>
      <FormField label="Maximum daily rate" htmlFor="catalog-max"><input id="catalog-max" type="number" min="0" step="0.01" value={form.max_price} onChange={e => setForm({ ...form, max_price: e.target.value })} /></FormField>
      <FormField label="Available from" htmlFor="catalog-from"><input id="catalog-from" type="date" value={form.available_from} onChange={e => setForm({ ...form, available_from: e.target.value })} /></FormField>
      <FormField label="Available to" htmlFor="catalog-to"><input id="catalog-to" type="date" value={form.available_to} onChange={e => setForm({ ...form, available_to: e.target.value })} /></FormField>
      <FormField label="Sort by" htmlFor="catalog-sort"><select id="catalog-sort" value={form.sort} onChange={e => setForm({ ...form, sort: e.target.value })}><option value="name">Name</option><option value="daily_rate">Daily rate</option><option value="created_at">Recently added</option></select></FormField>
      <FormField label="Order" htmlFor="catalog-order"><select id="catalog-order" value={form.order} onChange={e => setForm({ ...form, order: e.target.value })}><option value="asc">Ascending</option><option value="desc">Descending</option></select></FormField>
      {dateError && <p className="form-error filter-error" role="alert">{dateError}</p>}
      <button className="btn btn-primary filter-submit" type="submit">Apply filters</button>
    </form>
    {error && <ErrorBanner message={error} onRetry={() => void load(filters)} />}
    {loading ? <Spinner /> : results && <>
      <div className="catalog-results-heading"><h2>Available gear</h2><span className="muted">{results.total} {results.total === 1 ? "item" : "items"}</span></div>
      {results.items.length ? <div className="gear-grid">{results.items.map(item => <GearCard key={item.id} item={item} />)}</div> : <EmptyState title="No gear found" description="Try changing your search or filters." />}
      <Pagination page={results.page} size={results.size} total={results.total} onPageChange={setPage} ariaLabel="Catalog pages" />
    </>}
  </div>
}

function GearCard({ item }: { item: GearRead }) {
  return <article className="gear-card">
    <Link className="gear-card-image" to={`/gear/${item.id}`} aria-label={`View ${item.name}`}>
      {item.image_url ? <img src={item.image_url} alt={item.name} loading="lazy" /> : <span aria-hidden="true">✦</span>}
    </Link>
    <div className="gear-card-body"><div className="gear-card-meta"><span>{item.category_name}</span><StatusBadge status={item.status} /></div><h3><Link to={`/gear/${item.id}`}>{item.name}</Link></h3>{item.size_model && <p className="muted">{item.size_model}</p>}<p className="gear-price">{money(item.daily_rate)} <span>/ day</span></p><Link className="btn btn-ghost" to={`/gear/${item.id}`}>View details</Link></div>
  </article>
}
