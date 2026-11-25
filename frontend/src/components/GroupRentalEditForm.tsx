import { useState, type FormEvent } from "react"
import FormField from "./FormField"
import type { RentalRead, RentalUpdate } from "../types/rental"

type Props = {
  rental: RentalRead
  saving: boolean
  error: string
  onCancel: () => void
  onSave: (data: RentalUpdate) => Promise<void>
}

export default function GroupRentalEditForm({ rental, saving, error, onCancel, onSave }: Props) {
  const [dates, setDates] = useState({ start_date: rental.start_date, end_date: rental.end_date })
  const [validation, setValidation] = useState("")

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!dates.start_date || !dates.end_date || dates.end_date <= dates.start_date) {
      setValidation("Choose a start date and an end date after it.")
      return
    }
    setValidation("")
    await onSave(dates)
  }

  return <form className="group-rental-edit" onSubmit={submit} noValidate>
    <h4>Edit pending request dates</h4>
    <div className="rental-date-grid"><FormField label="Start date" htmlFor={`group-edit-start-${rental.id}`}><input id={`group-edit-start-${rental.id}`} type="date" value={dates.start_date} onChange={event => { setDates(current => ({ ...current, start_date: event.target.value })); setValidation("") }} /></FormField><FormField label="End date" htmlFor={`group-edit-end-${rental.id}`}><input id={`group-edit-end-${rental.id}`} type="date" min={dates.start_date || undefined} value={dates.end_date} onChange={event => { setDates(current => ({ ...current, end_date: event.target.value })); setValidation("") }} /></FormField></div>
    {validation && <p className="form-error" role="alert">{validation}</p>}{error && <p className="form-error" role="alert">{error}</p>}
    <div className="group-rental-actions"><button className="btn btn-primary" type="submit" disabled={saving}>{saving ? "Saving…" : "Save dates"}</button><button className="btn btn-ghost" type="button" onClick={onCancel} disabled={saving}>Stop editing</button></div>
  </form>
}
