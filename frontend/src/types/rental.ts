export type RentalStatus = "PENDING" | "APPROVED" | "REJECTED" | "ISSUED" | "RETURNED" | "CANCELLED"
export interface RentalItemRead { id: number; gear_item_id: number; gear_name: string; daily_rate_snapshot: number; deposit_snapshot: number; assigned_user_id: number | null; assigned_user_name: string | null }
export interface RentalRead { id: number; owner_id: number; owner_name: string; group_id: number | null; start_date: string; end_date: string; status: RentalStatus; total_cost: number; total_deposit: number; is_overdue: boolean; rejection_reason: string | null; issue_notes: string | null; return_notes: string | null; late_fee: number | null; created_at: string; items: RentalItemRead[] }
export interface RentalCreate { gear_item_ids: number[]; start_date: string; end_date: string; group_id?: number | null }
export interface RentalUpdate { start_date?: string; end_date?: string; gear_item_ids?: number[] }
export interface RejectRequest { reason: string }
export interface IssueRequest { notes?: string | null; deposit_received: boolean }
export interface ReturnRequest { return_date?: string | null; notes?: string | null }
export interface AssignmentItem { gear_item_id: number; user_id: number | null }
export interface AssignRequest { assignments: AssignmentItem[] }
