import { Navigate, Route, Routes } from "react-router-dom"
import Layout from "./components/Layout"
import ProtectedRoute from "./auth/ProtectedRoute"
import Login from "./pages/public/Login"
import Register from "./pages/public/Register"
import Forbidden from "./pages/public/Forbidden"
import NotFound from "./pages/public/NotFound"

export default function App() {
  return <Routes><Route element={<Layout />}>
    <Route path="/" element={<Navigate to="/login" replace />} />
    <Route path="/login" element={<ProtectedRoute guestOnly><Login /></ProtectedRoute>} />
    <Route path="/register" element={<ProtectedRoute guestOnly><Register /></ProtectedRoute>} />
    <Route path="/403" element={<Forbidden />} />
    <Route path="*" element={<NotFound />} />
  </Route></Routes>
}
