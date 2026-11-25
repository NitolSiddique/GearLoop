import { useState, type FormEvent } from "react"
import type { GroupDetail } from "../types/group"
import type { AssignmentItem, RentalRead } from "../types/rental"

type Props = {
  group: GroupDetail
  rental: RentalRead
  saving: boolean
  error: string
  onClose: () => void
  onSave: (assignments: AssignmentItem[]) => Promise<void>
}

export default function AssignmentDialog({ group, rental, saving, error, onClose, onSave }: Props) {
  const [values, setValues] = useState<Record<number, string>>(() => Object.fromEntries(rental.items.map(item => [item.gear_item_id, item.assigned_user_id === null ? "" : String(item.assigned_user_id)])))

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    await onSave(rental.items.map(item => ({ gear_item_id: item.gear_item_id, user_id: values[item.gear_item_id] ? Number(values[item.gear_item_id]) : null })))
  }

  return <div className="dialog-backdrop" onMouseDown={event => { if (event.target === event.currentTarget && !saving) onClose() }}>
    <section className="confirm-dialog assignment-dialog" role="dialog" aria-modal="true" aria-labelledby="assignment-title">
      <h2 id="assignment-title">Assign group rental items</h2>
      <p className="muted">Choose a group member for each item. Leave an item unassigned if needed.</p>
      <form onSubmit={submit}>
        {rental.items.map(item => <div className="field assignment-field" key={item.gear_item_id}><label htmlFor={`assignee-${item.gear_item_id}`}>{item.gear_name}</label><select id={`assignee-${item.gear_item_id}`} value={values[item.gear_item_id] ?? ""} onChange={event => setValues(current => ({ ...current, [item.gear_item_id]: event.target.value }))}><option value="">Unassigned</option>{group.members.map(member => <option key={member.user_id} value={member.user_id}>{member.full_name}</option>)}</select></div>)}
        {error && <div className="error" role="alert">{error}</div>}
        <div className="dialog-actions"><button className="btn btn-ghost" type="button" onClick={onClose} disabled={saving}>Close</button><button className="btn btn-primary" type="submit" disabled={saving}>{saving ? "Saving…" : "Save assignments"}</button></div>
      </form>
    </section>
  </div>
}
