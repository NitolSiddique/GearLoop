import { useState, type FormEvent } from "react"
import EmptyState from "./EmptyState"
import ErrorBanner from "./ErrorBanner"
import FormField from "./FormField"
import Spinner from "./Spinner"
import type { RentalCreate } from "../types/rental"
import type { GearRead } from "../types/gear"

type Props = {
  gear: GearRead[]
  loading: boolean
  loadError: string
  submitting: boolean
  submitError: string
  success: string
  fieldErrors: Record<string, string>
  onRetry: () => void
  onFieldChange: (field: string) => void
  onSubmit: (data: RentalCreate) => Promise<void>
}

export default function GroupRentalForm({ gear, loading, loadError, submitting, submitError, success, fieldErrors, onRetry, onFieldChange, onSubmit }: Props) {
  const [selected, setSelected] = useState<number[]>([])
  const [dates, setDates] = useState({ start_date: "", end_date: "" })
  const [validation, setValidation] = useState("")

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!selected.length) { setValidation("Choose at least one gear item."); return }
    if (!dates.start_date || !dates.end_date || dates.end_date <= dates.start_date) { setValidation("Choose a start date and an end date after it."); return }
    setValidation("")
    await onSubmit({ gear_item_ids: selected, ...dates })
  }

  function toggle(id: number) {
    setSelected(current => current.includes(id) ? current.filter(value => value !== id) : [...current, id])
    setValidation("")
  }

  return <form className="group-rental-form" onSubmit={submit} noValidate>
    <p className="muted">Create a rental request on behalf of this group.</p>
    {loadError && <ErrorBanner message={loadError} onRetry={onRetry} />}
    {loading ? <Spinner /> : gear.length ? <fieldset className="group-gear-picker"><legend>Gear items</legend>{gear.map(item => <label key={item.id} className="group-gear-option"><input type="checkbox" checked={selected.includes(item.id)} onChange={() => { toggle(item.id); onFieldChange("gear_item_ids") }} /><span>{item.name} <small className="muted">({item.category_name})</small></span></label>)}{fieldErrors.gear_item_ids && <small className="form-error" role="alert">{fieldErrors.gear_item_ids}</small>}</fieldset> : !loadError && <EmptyState title="No available gear" description="There is no available gear to include in a group rental right now." />}
    <div className="rental-date-grid"><FormField label="Start date" htmlFor="group-rental-start" error={fieldErrors.start_date}><input id="group-rental-start" type="date" value={dates.start_date} onChange={event => { setDates(current => ({ ...current, start_date: event.target.value })); setValidation(""); onFieldChange("start_date") }} /></FormField><FormField label="End date" htmlFor="group-rental-end" error={fieldErrors.end_date}><input id="group-rental-end" type="date" min={dates.start_date || undefined} value={dates.end_date} onChange={event => { setDates(current => ({ ...current, end_date: event.target.value })); setValidation(""); onFieldChange("end_date") }} /></FormField></div>
    {validation && <p className="form-error" role="alert">{validation}</p>}
    {submitError && <div className="error" role="alert">{submitError}</div>}
    {success && <p className="success-message" role="status">{success}</p>}
    <button className="btn btn-primary" type="submit" disabled={loading || submitting || !gear.length}>{submitting ? "Creating request…" : "Create group rental"}</button>
  </form>
}
