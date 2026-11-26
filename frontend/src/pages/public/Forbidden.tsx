import { Link } from "react-router-dom"
export default function Forbidden(){return <section className="message-card"><p className="eyebrow">403 · ACCESS RESTRICTED</p><h1>This area is restricted</h1><p className="muted">Your account does not have permission to view this page.</p><Link className="btn btn-primary" to="/">Back to GearLoop</Link></section>}
