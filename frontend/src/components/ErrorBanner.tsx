type Props = { message: string; onRetry?: () => void }
export default function ErrorBanner({ message, onRetry }: Props) {
  return <div className="error error-banner" role="alert"><span>{message}</span>{onRetry && <button className="btn btn-ghost" type="button" onClick={onRetry}>Retry</button>}</div>
}
