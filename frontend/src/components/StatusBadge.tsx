type Props = { status: string }

export default function StatusBadge({ status }: Props) {
  const label = status.toLowerCase().replaceAll("_", " ").replace(/\b\w/g, letter => letter.toUpperCase())
  return <span className={`status-badge status-${status.toLowerCase()}`}>{label}</span>
}
