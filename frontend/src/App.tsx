import { Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import ProtectedRoute from "./auth/ProtectedRoute";
import Login from "./pages/public/Login";
import AdminLogin from "./pages/public/AdminLogin";
import Register from "./pages/public/Register";
import Forbidden from "./pages/public/Forbidden";
import NotFound from "./pages/public/NotFound";
import Catalog from "./pages/public/Catalog";
import GearDetail from "./pages/public/GearDetail";
import NewRental from "./pages/user/NewRental";
import MyRentals from "./pages/user/MyRentals";
import RentalDetail from "./pages/user/RentalDetail";
import Groups from "./pages/user/Groups";
import GroupDetail from "./pages/user/GroupDetail";
import Profile from "./pages/user/Profile";
import AdminOverview from "./pages/admin/AdminOverview";
import AdminUsers from "./pages/admin/AdminUsers";
import AdminUserDetail from "./pages/admin/AdminUserDetail";
import AdminRentals from "./pages/admin/AdminRentals";
import AdminGroups from "./pages/admin/AdminGroups";
import AdminGear from "./pages/admin/AdminGear";
import AdminCategories from "./pages/admin/AdminCategories";
import AdminAudit from "./pages/admin/AdminAudit";
import AdminSecurity from "./pages/admin/AdminSecurity";

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<Catalog />} />
        <Route path="/gear/:id" element={<GearDetail />} />
        <Route
          path="/rentals/new"
          element={
            <ProtectedRoute permission="rental:create">
              <NewRental />
            </ProtectedRoute>
          }
        />
        <Route
          path="/my-rentals"
          element={
            <ProtectedRoute permission="rental:read:own">
              <MyRentals />
            </ProtectedRoute>
          }
        />
        <Route
          path="/rentals/:id"
          element={
            <ProtectedRoute permission={["rental:read:own", "rental:read:all"]}>
              <RentalDetail />
            </ProtectedRoute>
          }
        />
        <Route
          path="/admin"
          element={
            <ProtectedRoute permission="stats:read">
              <AdminOverview />
            </ProtectedRoute>
          }
        />
        <Route
          path="/admin/users"
          element={
            <ProtectedRoute permission="user:read">
              <AdminUsers />
            </ProtectedRoute>
          }
        />
        <Route
          path="/admin/users/:id"
          element={
            <ProtectedRoute permission="user:read">
              <AdminUserDetail />
            </ProtectedRoute>
          }
        />
        <Route
          path="/admin/rentals"
          element={
            <ProtectedRoute permission="rental:read:all">
              <AdminRentals />
            </ProtectedRoute>
          }
        />
        <Route
          path="/admin/groups"
          element={
            <ProtectedRoute permission="group:read:all">
              <AdminGroups />
            </ProtectedRoute>
          }
        />
        <Route
          path="/admin/gear"
          element={
            <ProtectedRoute permission="gear:write">
              <AdminGear />
            </ProtectedRoute>
          }
        />
        <Route
          path="/admin/categories"
          element={
            <ProtectedRoute permission="category:write">
              <AdminCategories />
            </ProtectedRoute>
          }
        />
        <Route
          path="/admin/audit"
          element={
            <ProtectedRoute permission="audit:read">
              <AdminAudit />
            </ProtectedRoute>
          }
        />
        <Route
          path="/admin/security"
          element={
            <ProtectedRoute permission="security:read">
              <AdminSecurity />
            </ProtectedRoute>
          }
        />
        <Route
          path="/groups"
          element={
            <ProtectedRoute>
              <Groups />
            </ProtectedRoute>
          }
        />
        <Route
          path="/groups/:id"
          element={
            <ProtectedRoute>
              <GroupDetail />
            </ProtectedRoute>
          }
        />
        <Route
          path="/profile"
          element={
            <ProtectedRoute>
              <Profile />
            </ProtectedRoute>
          }
        />
        <Route
          path="/login"
          element={
            <ProtectedRoute guestOnly>
              <Login />
            </ProtectedRoute>
          }
        />
        <Route path="/admin/login" element={<AdminLogin />} />
        <Route
          path="/register"
          element={
            <ProtectedRoute guestOnly>
              <Register />
            </ProtectedRoute>
          }
        />
        <Route path="/403" element={<Forbidden />} />
        <Route path="*" element={<NotFound />} />
      </Route>
    </Routes>
  );
}
