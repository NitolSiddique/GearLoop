# Frontend notes

## 1. Authentication and session flow

`frontend/src/main.tsx` mounts `App` inside `BrowserRouter`, `AuthProvider`, and
React `StrictMode`. `frontend/src/auth/AuthContext.tsx` begins in `loading` and
uses a ref to run session restoration once, despite StrictMode's development
effect replay. While restoration is pending, `ProtectedRoute.tsx` renders a
spinner and `NavBar.tsx` shows a loading spinner instead of guest links. The
provider calls `restore()` from `frontend/src/services/auth.ts`; that posts to
`/api/v1/auth/refresh`. A successful response puts the access token in the
module variable in `frontend/src/services/client.ts` and marks the user
authenticated. A failed restore marks the user as a guest.

The login form in `frontend/src/pages/public/Login.tsx` calls `useAuth().login`.
`AuthContext.tsx` delegates to `login()` in `services/auth.ts`, which sends the
email as `username` and the password as URL-encoded form data to
`/api/v1/auth/login`. The server sets the refresh token as an httpOnly cookie;
frontend code never reads or stores it. The returned access token stays in
memory only. The authenticated user and permissions stay in the context.

Pages call API functions in `frontend/src/services/`. Those functions use
`services/client.ts`, which attaches the in-memory bearer token and sends
requests with credentials included. On a 401 from a non-auth endpoint, the
client shares one in-flight refresh promise among concurrent requests, then
retries each original request once. If refresh returns a 401 with
`"Refresh token was just rotated, retry"`, it waits 500 ms and retries refresh
once. If refresh still fails, the client clears the token, calls the session
end handler in `AuthContext.tsx`, and navigates to `/login` with the session
expired message. The same session-ending behavior is used for requests made
through the CSV blob client.

Logout begins in `NavBar.tsx` and calls `logout()` in `AuthContext.tsx`.
`services/auth.ts` posts to `/api/v1/auth/logout`; after success the context
clears the user and navigates to `/login`. A 403 whose detail is exactly
`"Account is banned"` clears the token and user, then navigates to `/login`
with the banned message. Other 403 responses remain API errors for the page to
show. `ProtectedRoute.tsx` redirects unauthenticated users to login and sends
users without the needed permission to `/403`.

## 2. `frontend/src/` file map

```text
App.tsx                         Route table
main.tsx                        React entry point and providers
index.css                       Global styles, responsive rules, CSS variables
auth/
  AuthContext.tsx               Session state and auth actions
  ProtectedRoute.tsx            Login and permission route guard
components/
  AdminRentalActions.tsx        Admin rental status actions
  AssignmentDialog.tsx          Group rental item assignment form
  ConfirmDialog.tsx             Destructive action confirmation
  DataTable.tsx                 Horizontally scrollable reusable table
  EmptyState.tsx                Empty result presentation
  ErrorBanner.tsx               Error message and optional retry action
  FormField.tsx                 Label, input slot, hint, and field error
  GroupRentalEditForm.tsx       Edit group rental dates
  GroupRentalForm.tsx           Create a group rental
  Layout.tsx                    Shared navigation and route outlet
  NavBar.tsx                    Responsive role-aware navigation
  Pagination.tsx                Page controls
  ReasonDialog.tsx              Reason-required action dialog
  Spinner.tsx                   Accessible loading indicator
  StatusBadge.tsx               Rental and gear status label
pages/
  public/
    Catalog.tsx                 Public gear catalog and filters
    Forbidden.tsx               403 page
    GearDetail.tsx              Gear details and availability
    Login.tsx                   Login form
    NotFound.tsx                404 page
    Register.tsx                Registration form
  user/
    GroupDetail.tsx             Group members, rental requests, assignments
    Groups.tsx                  User group list and creation
    MyRentals.tsx               User rental list
    NewRental.tsx               Rental request form
    Profile.tsx                 User details, password, and sessions
    RentalDetail.tsx             Rental detail and available actions
  admin/
    AdminAudit.tsx              Audit event list and filters
    AdminCategories.tsx         Category management
    AdminGear.tsx               Gear management
    AdminGroups.tsx              Group moderation
    AdminOverview.tsx            Admin statistics
    AdminRentals.tsx             Rental moderation and overdue shortcut
    AdminSecurity.tsx             Failed login statistics
    AdminUserDetail.tsx           Admin user detail
    AdminUsers.tsx                User management
services/
  admin.ts                       Admin API calls and CSV downloads
  auth.ts                        Login, logout, and session restore calls
  categories.ts                  Category API calls
  client.ts                      Fetch wrapper, token, refresh, and errors
  gear.ts                        Public gear and availability API calls
  groups.ts                      Group API calls
  profile.ts                     Profile and session API calls
  rentals.ts                     Rental API calls
types/
  admin.ts                        Admin and audit types
  common.ts                       Shared pagination and field error types
  gear.ts                         Gear and category types
  group.ts                        Group and membership types
  rental.ts                       Rental types
  user.ts                         User and token types
```

## 3. Backend gaps

- The admin rentals API has no server-side `overdue` filter. The overdue
  shortcut filters only the currently loaded page, so an overdue rental on a
  different page is not shown by that shortcut. The UI says so in its empty
  result message.
- The audit API filters by numeric `actor_id`/`user_id`, not by a text user
  name or email. The audit page therefore asks for a User ID.
- No additional missing backend API behavior was identified during this
  Phase 7 review.

## 4. Known limitations

- The 360 px layout, menu behavior, browser console, and actual screen-reader
  behavior were reviewed from the source and styles; they were not exercised in
  a running browser during this phase.
- A successful production deployment is needed to verify the Vercel routing,
  deployed cookie attributes, CORS, and refresh behavior on the deployed
  domain.
- No backend changes or automated tests were made for this phase.

## 5. Verify on the live URL

- Open `/admin/users` directly and reload it; confirm the deep link returns the
  React app and session restoration completes without showing guest links.
- In browser storage/cookie tools, confirm the deployed refresh cookie is
  present, httpOnly, scoped to the deployed domain, and sent on refresh.
- Confirm browser requests to `/api/*` reach the backend and pass the deployed
  CORS policy, including credentialed refresh requests.
- Shorten or wait out access-token expiry, then confirm a Vercel API request
  refreshes once and retries, including the 500 ms rotated-token retry path
  when two requests refresh at the same time.
```
