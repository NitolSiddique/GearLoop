import { useCallback, useEffect, useState, type FormEvent } from "react"
import { Link, useNavigate } from "react-router-dom"
import EmptyState from "../../components/EmptyState"
import ErrorBanner from "../../components/ErrorBanner"
import FormField from "../../components/FormField"
import Spinner from "../../components/Spinner"
import { ApiError } from "../../services/client"
import { createGroup, listGroups } from "../../services/groups"
import type { FieldError } from "../../types/common"
import type { GroupSummary } from "../../types/group"

export default function Groups() {
  const navigate = useNavigate()
  const [groups, setGroups] = useState<GroupSummary[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")
  const [showCreate, setShowCreate] = useState(false)
  const [saving, setSaving] = useState(false)
  const [form, setForm] = useState({ name: "", description: "" })
  const [formError, setFormError] = useState("")
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({})

  const load = useCallback(async () => {
    setLoading(true); setError("")
    try { setGroups(await listGroups()) }
    catch (caught) { setError(caught instanceof Error ? caught.message : "We couldn't load your groups.") }
    finally { setLoading(false) }
  }, [])

  useEffect(() => { void load() }, [load])

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setFormError(""); setFieldErrors({})
    if (!form.name.trim()) { setFieldErrors({ name: "Enter a group name." }); return }
    setSaving(true)
    try {
      const group = await createGroup({ name: form.name.trim(), ...(form.description.trim() ? { description: form.description.trim() } : {}) })
      navigate(`/groups/${group.id}`)
    } catch (caught) {
      if (caught instanceof ApiError) {
        setFormError(caught.detail)
        const fields: Record<string, string> = {}
        for (const issue of caught.fieldErrors as FieldError[]) fields[issue.field] = issue.message
        setFieldErrors(fields)
      } else setFormError(caught instanceof Error ? caught.message : "We couldn't create this group.")
    } finally { setSaving(false) }
  }

  return <section className="groups-page">
    <header className="groups-header"><div><p className="eyebrow">Shared rentals</p><h1>My groups</h1><p className="muted">Plan and manage gear rentals with your group.</p></div><button className="btn btn-primary" type="button" onClick={() => setShowCreate(open => !open)}>{showCreate ? "Close form" : "Create group"}</button></header>
    {showCreate && <form className="group-create-form card" onSubmit={submit} noValidate><h2>Create a group</h2><FormField label="Group name" htmlFor="group-name" error={fieldErrors.name}><input id="group-name" value={form.name} maxLength={100} onChange={event => setForm(current => ({ ...current, name: event.target.value }))} /></FormField><FormField label="Description" htmlFor="group-description" error={fieldErrors.description}><textarea id="group-description" rows={3} value={form.description} maxLength={500} onChange={event => setForm(current => ({ ...current, description: event.target.value }))} /></FormField>{formError && <ErrorBanner message={formError} />}<button className="btn btn-primary" type="submit" disabled={saving}>{saving ? "Creating…" : "Create group"}</button></form>}
    {error && <ErrorBanner message={error} onRetry={() => void load()} />}
    {loading ? <Spinner /> : groups.length ? <div className="group-grid">{groups.map(group => <article className="group-card" key={group.id}><p className="eyebrow">{group.member_count} {group.member_count === 1 ? "member" : "members"}</p><h2>{group.name}</h2>{group.description && <p className="muted group-description">{group.description}</p>}<Link className="btn btn-ghost" to={`/groups/${group.id}`}>Open group</Link></article>)}</div> : <EmptyState title="No groups yet" description="Create a group to coordinate shared gear rentals." action={<button className="btn btn-primary" type="button" onClick={() => setShowCreate(true)}>Create group</button>} />}
  </section>
}
