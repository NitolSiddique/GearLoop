import { useCallback, useEffect, useState, type FormEvent } from "react"
import { Link, useNavigate, useParams } from "react-router-dom"
import AssignmentDialog from "../../components/AssignmentDialog"
import ConfirmDialog from "../../components/ConfirmDialog"
import EmptyState from "../../components/EmptyState"
import ErrorBanner from "../../components/ErrorBanner"
import FormField from "../../components/FormField"
import GroupRentalForm from "../../components/GroupRentalForm"
import GroupRentalEditForm from "../../components/GroupRentalEditForm"
import Pagination from "../../components/Pagination"
import Spinner from "../../components/Spinner"
import StatusBadge from "../../components/StatusBadge"
import { ApiError } from "../../services/client"
import { assignGroupRental, addGroupMember, createGroupRental, deleteGroup, getGroup, listGroupRentals, listGroups, removeGroupMember, updateGroup, updateGroupMember } from "../../services/groups"
import { listGear } from "../../services/gear"
import type { GearRead } from "../../types/gear"
import type { FieldError, PageResult } from "../../types/common"
import type { GroupDetail as GroupInfo, MemberRead } from "../../types/group"
import type { AssignmentItem, RentalRead, RentalStatus, RentalUpdate } from "../../types/rental"
import { updateRental } from "../../services/rentals"

const PAGE_SIZE = 6
const rentalStatuses: Array<RentalStatus | "ALL"> = ["ALL", "PENDING", "APPROVED", "REJECTED", "ISSUED", "RETURNED", "CANCELLED"]
const showDate = (value: string) => new Date(`${value}T00:00:00`).toLocaleDateString()
const showAmount = (value: number) => `$${new Intl.NumberFormat(undefined, { maximumFractionDigits: 2 }).format(value)}`

type Confirmation = { type: "delete-group" } | { type: "remove-member"; member: MemberRead } | null

function friendlyError(error: unknown): string {
  if (error instanceof ApiError && error.status === 404) return "This group could not be found. It may have been removed or you may no longer be a member."
  if (error instanceof ApiError && error.status === 403) return "You don't have permission to access or change this group."
  return error instanceof Error ? error.message : "Something went wrong. Please try again."
}

export default function GroupDetail() {
  const { id: rawId } = useParams()
  const id = Number(rawId)
  const navigate = useNavigate()
  const [group, setGroup] = useState<GroupInfo | null>(null)
  const [rentals, setRentals] = useState<PageResult<RentalRead> | null>(null)
  const [gear, setGear] = useState<GearRead[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")
  const [gearLoading, setGearLoading] = useState(false)
  const [gearError, setGearError] = useState("")
  const [status, setStatus] = useState<RentalStatus | "ALL">("ALL")
  const [page, setPage] = useState(1)
  const [actionError, setActionError] = useState("")
  const [actionSuccess, setActionSuccess] = useState("")
  const [confirmation, setConfirmation] = useState<Confirmation>(null)
  const [confirmBusy, setConfirmBusy] = useState(false)
  const [saving, setSaving] = useState(false)
  const [rentalFormError, setRentalFormError] = useState("")
  const [rentalFieldErrors, setRentalFieldErrors] = useState<Record<string, string>>({})
  const [rentalSuccess, setRentalSuccess] = useState("")
  const [assignmentRental, setAssignmentRental] = useState<RentalRead | null>(null)
  const [assignmentSaving, setAssignmentSaving] = useState(false)
  const [assignmentError, setAssignmentError] = useState("")
  const [editingRentalId, setEditingRentalId] = useState<number | null>(null)
  const [editRentalSaving, setEditRentalSaving] = useState(false)
  const [editRentalError, setEditRentalError] = useState("")
  const [showRename, setShowRename] = useState(false)
  const [renameValues, setRenameValues] = useState({ name: "", description: "" })
  const [renameError, setRenameError] = useState("")
  const [renameFieldErrors, setRenameFieldErrors] = useState<Record<string, string>>({})
  const [memberEmail, setMemberEmail] = useState("")
  const [memberFlags, setMemberFlags] = useState({ can_create: false, can_update: false, can_assign: false })
  const [memberError, setMemberError] = useState("")
  const [memberFieldError, setMemberFieldError] = useState("")

  const load = useCallback(async (targetPage = page) => {
    if (!Number.isInteger(id) || id < 1) { setError("That group could not be found."); setLoading(false); return }
    setLoading(true); setError("")
    try {
      const [detail, rentalPage] = await Promise.all([
        getGroup(id),
        listGroupRentals(id, { status: status === "ALL" ? undefined : status, page: targetPage, size: PAGE_SIZE }),
      ])
      setGroup(detail); setRentals(rentalPage); setRenameValues({ name: detail.name, description: detail.description ?? "" })
    } catch (caught) { setError(friendlyError(caught)) }
    finally { setLoading(false) }
  }, [id, page, status])

  useEffect(() => { void load() }, [load])

  const loadGear = useCallback(async () => {
    setGearLoading(true); setGearError("")
    try {
      const pageResult = await listGear({ status: "AVAILABLE", page: 1, size: 100, sort: "name", order: "asc" })
      setGear(pageResult.items.filter(item => item.status === "AVAILABLE"))
    } catch (caught) { setGearError(friendlyError(caught)) }
    finally { setGearLoading(false) }
  }, [])

  useEffect(() => { if (group?.my_permissions.create) void loadGear() }, [group?.my_permissions.create, loadGear])

  async function submitGroupRental(data: { gear_item_ids: number[]; start_date: string; end_date: string }) {
    if (!group) return
    setSaving(true); setRentalFormError(""); setRentalFieldErrors({}); setRentalSuccess(""); setActionError("")
    try {
      await createGroupRental(group.id, data)
      setRentalSuccess("Group rental request created.")
      setPage(1)
      await load(1)
    } catch (caught) {
      setRentalFormError(friendlyError(caught))
      if (caught instanceof ApiError) setRentalFieldErrors(Object.fromEntries(caught.fieldErrors.map((issue: FieldError) => [issue.field, issue.message])))
    }
    finally { setSaving(false) }
  }

  async function saveAssignments(assignments: AssignmentItem[]) {
    if (!assignmentRental) return
    setAssignmentSaving(true); setAssignmentError("")
    try {
      await assignGroupRental(assignmentRental.id, { assignments })
      setAssignmentRental(null); setActionSuccess("Rental assignments saved.")
      await load()
    } catch (caught) { setAssignmentError(friendlyError(caught)) }
    finally { setAssignmentSaving(false) }
  }

  async function saveGroupRentalDates(rentalId: number, data: RentalUpdate) {
    setEditRentalSaving(true); setEditRentalError("")
    try {
      await updateRental(rentalId, data)
      setEditingRentalId(null); setActionSuccess("Group rental request updated.")
      await load()
    } catch (caught) { setEditRentalError(friendlyError(caught)) }
    finally { setEditRentalSaving(false) }
  }

  async function submitRename(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!group) return
    if (!renameValues.name.trim()) { setRenameError("Enter a group name."); setRenameFieldErrors({ name: "Enter a group name." }); return }
    setSaving(true); setRenameError(""); setRenameFieldErrors({}); setActionError("")
    try {
      const updated = await updateGroup(group.id, { name: renameValues.name.trim(), description: renameValues.description.trim() || null })
      setGroup(updated); setShowRename(false); setActionSuccess("Group details updated.")
    } catch (caught) {
      setRenameError(friendlyError(caught))
      if (caught instanceof ApiError) setRenameFieldErrors(Object.fromEntries(caught.fieldErrors.map((issue: FieldError) => [issue.field, issue.message])))
    }
    finally { setSaving(false) }
  }

  async function submitMember(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!group) return
    if (!memberEmail.trim()) { setMemberError("Enter the member's email address."); setMemberFieldError("Enter the member's email address."); return }
    setSaving(true); setMemberError(""); setMemberFieldError(""); setActionError("")
    try {
      await addGroupMember(group.id, { email: memberEmail.trim(), ...memberFlags })
      setMemberEmail(""); setMemberFlags({ can_create: false, can_update: false, can_assign: false }); setActionSuccess("Member added to the group.")
      await load()
    } catch (caught) {
      setMemberError(friendlyError(caught))
      if (caught instanceof ApiError) {
        const emailIssue = caught.fieldErrors.find(issue => issue.field.includes("email"))
        if (emailIssue) setMemberFieldError(emailIssue.message)
      }
    }
    finally { setSaving(false) }
  }

  async function updateMemberPermission(member: MemberRead, permission: "can_create" | "can_update" | "can_assign", checked: boolean) {
    if (!group) return
    setActionError(""); setActionSuccess("")
    try {
      await updateGroupMember(group.id, member.user_id, { [permission]: checked })
      setActionSuccess(`Permissions updated for ${member.full_name}.`)
      await load()
    } catch (caught) { setActionError(friendlyError(caught)) }
  }

  async function confirmDestructiveAction() {
    if (!group || !confirmation) return
    setConfirmBusy(true); setActionError("")
    try {
      if (confirmation.type === "delete-group") {
        await deleteGroup(group.id); navigate("/groups", { replace: true }); return
      }
      await removeGroupMember(group.id, confirmation.member.user_id)
      setActionSuccess(`${confirmation.member.full_name} was removed from the group.`)
      setConfirmation(null); await load()
    } catch (caught) { setActionError(friendlyError(caught)); setConfirmation(null) }
    finally { setConfirmBusy(false) }
  }

  if (loading) return <Spinner />
  if (error) return <section className="groups-page"><ErrorBanner message={error} onRetry={() => void load()} /><Link to="/groups">Back to groups</Link></section>
  if (!group || !rentals) return null

  const isOwner = group.my_role === "owner"
  return <section className="groups-page group-detail-page">
    <Link className="back-link" to="/groups">← Back to groups</Link>
    <header className="groups-header"><div><p className="eyebrow">{group.member_count} {group.member_count === 1 ? "member" : "members"} · {group.my_role}</p><h1>{group.name}</h1>{group.description && <p className="muted">{group.description}</p>}</div>{isOwner && <div className="group-owner-actions"><button className="btn btn-ghost" type="button" onClick={() => setShowRename(open => !open)}>{showRename ? "Close edit" : "Edit group"}</button><button className="btn btn-danger" type="button" onClick={() => setConfirmation({ type: "delete-group" })}>Delete group</button></div>}</header>
    {actionError && <ErrorBanner message={actionError} />}{actionSuccess && <p className="success-message" role="status">{actionSuccess}</p>}
    {showRename && isOwner && <form className="group-management-card" onSubmit={submitRename} noValidate><h2>Edit group</h2><FormField label="Group name" htmlFor="rename-group-name" error={renameFieldErrors.name}><input id="rename-group-name" maxLength={100} value={renameValues.name} onChange={event => setRenameValues(current => ({ ...current, name: event.target.value }))} /></FormField><FormField label="Description" htmlFor="rename-group-description" error={renameFieldErrors.description}><textarea id="rename-group-description" rows={3} maxLength={500} value={renameValues.description} onChange={event => setRenameValues(current => ({ ...current, description: event.target.value }))} /></FormField>{renameError && <ErrorBanner message={renameError} />}<button className="btn btn-primary" type="submit" disabled={saving}>{saving ? "Saving…" : "Save group"}</button></form>}

    <section className="group-section"><div className="group-section-header"><div><h2>Members</h2><p className="muted">Group members can be assigned items in group rentals.</p></div></div>
      {group.members.length ? <div className="member-table-wrap"><table className="member-table"><thead><tr><th>Member</th><th>Role</th>{isOwner && <><th>Create rentals</th><th>Update rentals</th><th>Assign items</th><th>Actions</th></>}</tr></thead><tbody>{group.members.map(member => <tr key={member.user_id}><td><strong>{member.full_name}</strong><span className="member-email">{member.email}</span></td><td>{member.role}</td>{isOwner && <><td>{member.role === "owner" ? "—" : <PermissionCheckbox label={`Allow ${member.full_name} to create group rentals`} checked={member.can_create} onChange={checked => void updateMemberPermission(member, "can_create", checked)} />}</td><td>{member.role === "owner" ? "—" : <PermissionCheckbox label={`Allow ${member.full_name} to update group rentals`} checked={member.can_update} onChange={checked => void updateMemberPermission(member, "can_update", checked)} />}</td><td>{member.role === "owner" ? "—" : <PermissionCheckbox label={`Allow ${member.full_name} to assign items`} checked={member.can_assign} onChange={checked => void updateMemberPermission(member, "can_assign", checked)} />}</td><td>{member.role !== "owner" ? <button className="btn btn-ghost" type="button" onClick={() => setConfirmation({ type: "remove-member", member })}>Remove</button> : "—"}</td></>}</tr>)}</tbody></table></div> : <EmptyState title="No members listed" description="Add a member to start coordinating group rentals." />}
      {isOwner && <form className="add-member-form group-management-card" onSubmit={submitMember} noValidate><h3>Add a member</h3><FormField label="Member email" htmlFor="member-email" error={memberFieldError}><input id="member-email" type="email" autoComplete="email" value={memberEmail} onChange={event => { setMemberEmail(event.target.value); setMemberFieldError("") }} placeholder="name@example.com" /></FormField><fieldset className="permission-checkboxes"><legend>Group permissions</legend><label><input type="checkbox" checked={memberFlags.can_create} onChange={event => setMemberFlags(current => ({ ...current, can_create: event.target.checked }))} /> Create group rentals</label><label><input type="checkbox" checked={memberFlags.can_update} onChange={event => setMemberFlags(current => ({ ...current, can_update: event.target.checked }))} /> Update group rentals</label><label><input type="checkbox" checked={memberFlags.can_assign} onChange={event => setMemberFlags(current => ({ ...current, can_assign: event.target.checked }))} /> Assign rental items</label></fieldset>{memberError && <ErrorBanner message={memberError} />}<button className="btn btn-primary" type="submit" disabled={saving}>{saving ? "Adding…" : "Add member"}</button></form>}
    </section>

    {group.my_permissions.create && <section className="group-section"><h2>Create a group rental</h2><div className="group-management-card"><GroupRentalForm gear={gear} loading={gearLoading} loadError={gearError} submitting={saving} submitError={rentalFormError} success={rentalSuccess} fieldErrors={rentalFieldErrors} onRetry={() => void loadGear()} onFieldChange={field => setRentalFieldErrors(current => ({ ...current, [field]: "" }))} onSubmit={submitGroupRental} /></div></section>}

    <section className="group-section"><div className="group-section-header"><div><h2>Group rentals</h2><p className="muted">Requests made for this group.</p></div><div className="rental-status-filter"><label htmlFor="group-rental-status">Status</label><select id="group-rental-status" value={status} onChange={event => { setStatus(event.target.value as RentalStatus | "ALL"); setPage(1) }}>{rentalStatuses.map(value => <option key={value} value={value}>{value === "ALL" ? "All statuses" : value[0] + value.slice(1).toLowerCase()}</option>)}</select></div></div>
      {rentals.items.length ? <><div className="group-rental-list">{rentals.items.map(rental => <article className="group-rental-card" key={rental.id}><div className="group-rental-heading"><div><p className="muted">Rental #{rental.id}</p><h3>{rental.items.map(item => item.gear_name).join(", ") || "Gear rental"}</h3></div><StatusBadge status={rental.status} /></div><p>{showDate(rental.start_date)} – {showDate(rental.end_date)} · Total {showAmount(rental.total_cost)}</p><ul className="group-rental-items">{rental.items.map(item => <li key={item.gear_item_id}><span>{item.gear_name}</span><span className="muted">{item.assigned_user_name ? `Assigned to ${item.assigned_user_name}` : "Unassigned"}</span></li>)}</ul>{editingRentalId === rental.id ? <GroupRentalEditForm rental={rental} saving={editRentalSaving} error={editRentalError} onCancel={() => { setEditingRentalId(null); setEditRentalError("") }} onSave={data => saveGroupRentalDates(rental.id, data)} /> : <div className="group-rental-actions">{group.my_permissions.update && rental.status === "PENDING" && <button className="btn btn-ghost" type="button" onClick={() => { setEditRentalError(""); setEditingRentalId(rental.id) }}>Edit request</button>}{group.my_permissions.assign && rental.items.length > 0 && <button className="btn btn-ghost" type="button" onClick={() => { setAssignmentError(""); setAssignmentRental(rental) }}>Assign items</button>}</div>}</article>)}</div><Pagination page={rentals.page} size={rentals.size} total={rentals.total} onPageChange={setPage} ariaLabel="Group rental pages" /></> : <EmptyState title="No group rentals yet" description={status === "ALL" ? "Create a group rental request to get started." : `There are no ${status.toLowerCase()} group rentals.`} />}
    </section>
    <ConfirmDialog open={confirmation !== null} title={confirmation?.type === "delete-group" ? "Delete this group?" : "Remove this member?"} description={confirmation?.type === "delete-group" ? "This group and its membership will be deleted. This action cannot be undone." : `Remove ${confirmation?.type === "remove-member" ? confirmation.member.full_name : "this member"} from the group?`} confirmLabel={confirmation?.type === "delete-group" ? "Delete group" : "Remove member"} cancelLabel="Go back" busy={confirmBusy} onConfirm={() => void confirmDestructiveAction()} onCancel={() => setConfirmation(null)} />
    {assignmentRental && <AssignmentDialog group={group} rental={assignmentRental} saving={assignmentSaving} error={assignmentError} onClose={() => setAssignmentRental(null)} onSave={saveAssignments} />}
  </section>
}

function PermissionCheckbox({ label, checked, onChange }: { label: string; checked: boolean; onChange: (value: boolean) => void }) {
  return <label className="permission-toggle"><span className="visually-hidden">{label}</span><input type="checkbox" aria-label={label} checked={checked} onChange={event => onChange(event.target.checked)} /></label>
}
