import { Link } from "react-router-dom"
import { useState } from "react"
import { useAuth } from "../auth/AuthContext"
export default function NavBar(){
  const {status,user,logout,can}=useAuth()
  const [open,setOpen]=useState(false)
  return <header className="topbar"><Link className="brand" to="/">GearLoop<span>+</span></Link><button className="menu-toggle" type="button" onClick={()=>setOpen(!open)} aria-label="Toggle menu" aria-expanded={open}>☰</button><nav className={open?"nav open":"nav"}>
    {status==="loading"?<span>Loading session…</span>:user?<>
      {can("rental:read:own")&&<Link to="/my-rentals" onClick={()=>setOpen(false)}>My rentals</Link>}
      {can("rental:create")&&<Link to="/rentals/new" onClick={()=>setOpen(false)}>Request gear</Link>}
      <Link to="/groups" onClick={()=>setOpen(false)}>Groups</Link><Link to="/profile" onClick={()=>setOpen(false)}>Profile</Link>{can("user:read")&&<><Link to="/admin" onClick={()=>setOpen(false)}>Overview</Link><Link to="/admin/users" onClick={()=>setOpen(false)}>Users</Link><Link to="/admin/rentals" onClick={()=>setOpen(false)}>Rentals</Link><Link to="/admin/groups" onClick={()=>setOpen(false)}>Groups admin</Link></>}<span className="user-name">{user.full_name}</span><button className="btn btn-ghost" type="button" onClick={()=>void logout()}>Log out</button>
    </>:<><Link to="/login">Log in</Link><Link className="btn btn-primary" to="/register">Create account</Link></>}
  </nav></header>
}
