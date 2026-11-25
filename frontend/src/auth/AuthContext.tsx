import { createContext, useContext, useEffect, useRef, useState, type ReactNode } from "react"
import { useNavigate } from "react-router-dom"
import { login as loginRequest, logout as logoutRequest, restore } from "../services/auth"
import { setSessionEndHandler } from "../services/client"
import type { User } from "../types/user"
type State = { status: "loading" | "authenticated" | "guest"; user: User | null; message: string; login: (email: string, password: string) => Promise<void>; logout: () => Promise<void>; updateUser: (user: User) => void; can: (permission: string) => boolean; clearMessage: () => void }
const Context = createContext<State | null>(null)
export function AuthProvider({ children }: { children: ReactNode }) {
 const [user,setUser]=useState<User|null>(null), [status,setStatus]=useState<State["status"]>("loading"), [message,setMessage]=useState(""); const started=useRef(false); const navigate=useNavigate()
 useEffect(()=>{ setSessionEndHandler((m)=>{setUser(null);setStatus("guest");setMessage(m);navigate("/login",{replace:true})}); if(started.current)return;started.current=true;restore().then(r=>{setUser(r.user);setStatus("authenticated")}).catch(()=>setStatus("guest")) },[navigate])
 async function signIn(email:string,password:string){const r=await loginRequest(email,password);setUser(r.user);setStatus("authenticated");setMessage("");navigate("/",{replace:true})}
 async function signOut(){await logoutRequest();setUser(null);setStatus("guest");navigate("/login",{replace:true})}
 return <Context.Provider value={{status,user,message,login:signIn,logout:signOut,updateUser:setUser,can:p=>!!user?.permissions.includes(p),clearMessage:()=>setMessage("")}}>{children}</Context.Provider>
}
export function useAuth(){const value=useContext(Context);if(!value)throw new Error("useAuth must be used inside AuthProvider");return value}
