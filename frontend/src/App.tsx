import { Route, Routes } from "react-router-dom"
import Layout from "./components/Layout"
import ProtectedRoute from "./auth/ProtectedRoute"
import Login from "./pages/public/Login"
import Register from "./pages/public/Register"
import Forbidden from "./pages/public/Forbidden"
import NotFound from "./pages/public/NotFound"
import Catalog from "./pages/public/Catalog"
import GearDetail from "./pages/public/GearDetail"
import NewRental from "./pages/user/NewRental"
import MyRentals from "./pages/user/MyRentals"
import RentalDetail from "./pages/user/RentalDetail"
import Groups from "./pages/user/Groups"
import GroupDetail from "./pages/user/GroupDetail"
import Profile from "./pages/user/Profile"

export default function App() {
  return <Routes><Route element={<Layout />}>
    <Route path="/" element={<Catalog />} />
    <Route path="/gear/:id" element={<GearDetail />} />
    <Route path="/rentals/new" element={<ProtectedRoute permission="rental:create"><NewRental /></ProtectedRoute>} />
    <Route path="/rentals" element={<ProtectedRoute permission="rental:read"><MyRentals /></ProtectedRoute>} />
    <Route path="/rentals/:id" element={<ProtectedRoute permission="rental:read"><RentalDetail /></ProtectedRoute>} />
    <Route path="/groups" element={<ProtectedRoute><Groups /></ProtectedRoute>} />
    <Route path="/groups/:id" element={<ProtectedRoute><GroupDetail /></ProtectedRoute>} />
    <Route path="/profile" element={<ProtectedRoute><Profile /></ProtectedRoute>} />
    <Route path="/login" element={<ProtectedRoute guestOnly><Login /></ProtectedRoute>} />
    <Route path="/register" element={<ProtectedRoute guestOnly><Register /></ProtectedRoute>} />
    <Route path="/403" element={<Forbidden />} />
    <Route path="*" element={<NotFound />} />
  </Route></Routes>
}
