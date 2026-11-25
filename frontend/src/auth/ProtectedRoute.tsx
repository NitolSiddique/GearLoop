import { Navigate, useLocation } from "react-router-dom"
import type { ReactNode } from "react"
import { useAuth } from "./AuthContext"
import Spinner from "../components/Spinner"
export default function ProtectedRoute({ children, permission, guestOnly=false }: { children: ReactNode; permission?: string | string[]; guestOnly?: boolean }) {
 const {status,user,can}=useAuth(), location=useLocation()
 if(status==="loading")return <Spinner />
 if(guestOnly)return user?<Navigate to="/" replace />:<>{children}</>
 if(!user)return <Navigate to="/login" replace state={{from:location.pathname}} />
 if(permission&&(Array.isArray(permission)?!permission.some(can):!can(permission)))return <Navigate to="/403" replace />
 return <>{children}</>
}
