type Props = { page: number; size: number; total: number; onPageChange: (page: number) => void; ariaLabel?: string }

export default function Pagination({ page, size, total, onPageChange, ariaLabel = "Pages" }: Props) {
  const pages = Math.max(1, Math.ceil(total / size))
  if (total <= size) return null
  return <nav className="pagination" aria-label={ariaLabel}>
    <button className="btn btn-ghost" type="button" disabled={page <= 1} onClick={() => onPageChange(page - 1)}>Previous</button>
    <span aria-live="polite">Page {page} of {pages}</span>
    <button className="btn btn-ghost" type="button" disabled={page >= pages} onClick={() => onPageChange(page + 1)}>Next</button>
  </nav>
}
