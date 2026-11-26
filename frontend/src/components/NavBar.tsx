import { Link } from "react-router-dom";
import { useState } from "react";
import { useAuth } from "../auth/AuthContext";
import Spinner from "./Spinner";
export default function NavBar() {
  const { status, user, logout, can } = useAuth();
  const [open, setOpen] = useState(false);
  return (
    <header className="topbar">
      <Link className="brand" to="/">
        GearLoop<span>+</span>
      </Link>
      <button
        className="menu-toggle"
        type="button"
        onClick={() => setOpen((current) => !current)}
        aria-label={open ? "Close menu" : "Open menu"}
        aria-expanded={open}
        aria-controls="primary-navigation"
      >
        ☰
      </button>
      <nav
        id="primary-navigation"
        className={open ? "nav open" : "nav"}
        aria-label="Primary navigation"
      >
        {status === "loading" ? (
          <Spinner />
        ) : user ? (
          <>
            {can("rental:read:own") && (
              <Link to="/my-rentals" onClick={() => setOpen(false)}>
                My rentals
              </Link>
            )}
            {can("rental:create") && (
              <Link to="/rentals/new" onClick={() => setOpen(false)}>
                Request gear
              </Link>
            )}
            <Link to="/groups" onClick={() => setOpen(false)}>
              Groups
            </Link>
            <Link to="/profile" onClick={() => setOpen(false)}>
              Profile
            </Link>
            {user.role === "ADMIN" && (
              <Link to="/admin" onClick={() => setOpen(false)}>
                Admin
              </Link>
            )}
            {can("user:read") && (
              <>
                <Link to="/admin" onClick={() => setOpen(false)}>
                  Overview
                </Link>
                <Link to="/admin/users" onClick={() => setOpen(false)}>
                  Users
                </Link>
              </>
            )}
            {can("rental:read:all") && (
              <Link to="/admin/rentals" onClick={() => setOpen(false)}>
                Rentals admin
              </Link>
            )}
            {can("group:read:all") && (
              <Link to="/admin/groups" onClick={() => setOpen(false)}>
                Groups admin
              </Link>
            )}
            {can("gear:write") && (
              <Link to="/admin/gear" onClick={() => setOpen(false)}>
                Gear admin
              </Link>
            )}
            {can("category:write") && (
              <Link to="/admin/categories" onClick={() => setOpen(false)}>
                Categories
              </Link>
            )}
            {can("audit:read") && (
              <Link to="/admin/audit" onClick={() => setOpen(false)}>
                Audit
              </Link>
            )}
            {can("security:read") && (
              <Link to="/admin/security" onClick={() => setOpen(false)}>
                Security
              </Link>
            )}
            <span className="user-name">{user.full_name}</span>
            <button
              className="btn btn-ghost"
              type="button"
              onClick={() => void logout()}
            >
              Log out
            </button>
          </>
        ) : (
          <>
            <Link to="/" onClick={() => setOpen(false)}>
              Catalog
            </Link>
            <Link to="/login" onClick={() => setOpen(false)}>
              Sign in
            </Link>
            <Link
              className="btn btn-primary"
              to="/register"
              onClick={() => setOpen(false)}
            >
              Register
            </Link>
            <Link
              className="nav-admin-link"
              to="/admin/login"
              onClick={() => setOpen(false)}
            >
              Admin
            </Link>
          </>
        )}
      </nav>
    </header>
  );
}
