type Props = { message: string; onRetry?: () => void }
export default function ErrorBanner({ message, onRetry }: Props) { return <div className="error" role="alert"><span>{message}</span>{onRetry && <button className="button ghost" type="button" onClick={onRetry}>Retry</button>}</div> }
