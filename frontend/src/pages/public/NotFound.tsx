import { Link } from "react-router-dom"
export default function NotFound(){return <section className="message-card"><p className="eyebrow">404 · PAGE NOT FOUND</p><h1>Looks like a wrong turn</h1><p className="muted">That page isn’t here. Your next adventure still is.</p><Link className="btn btn-primary" to="/">Go home</Link></section>}
