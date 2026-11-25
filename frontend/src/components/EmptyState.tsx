type Props = { title: string; message?: string; action?: React.ReactNode }
export default function EmptyState({ title, message, action }: Props) { return <section className="empty-state"><h2>{title}</h2>{message && <p className="muted">{message}</p>}{action}</section> }
