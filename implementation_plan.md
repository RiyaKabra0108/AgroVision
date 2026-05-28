# Implementation Plan: User Registration (Sign Up) Flow

We will add a beautiful, database-backed registration ("Sign Up") flow to the AgriVision application so users can create accounts and log in securely.

## User Review Required

> [!NOTE]
> - We will use python's built-in **SQLite** database (`users.db`) to persist user accounts. This requires no external database engines or complex setups, making it lightweight and reliable.
> - Password security will be implemented using **Werkzeug's secure password hashing** (`generate_password_hash` and `check_password_hash`), which is standard, cryptographically secure, and already bundled with Flask.
> - During database initialization, the default `admin` / `password` account will automatically be created so that the standard demo login credentials continue to work out-of-the-box.

---

## Proposed Changes

### Database Layer

#### [NEW] `users.db` (SQLite Database)
- **Table**: `users`
- **Columns**:
  - `id`: `INTEGER PRIMARY KEY AUTOINCREMENT`
  - `username`: `TEXT UNIQUE NOT NULL`
  - `password_hash`: `TEXT NOT NULL`

---

### Backend Logic

#### [MODIFY] `app.py`
- Import `sqlite3` and `werkzeug.security` (`generate_password_hash`, `check_password_hash`).
- Add a helper function `init_db()` that:
  - Connects to `users.db`.
  - Creates the `users` table if it doesn't exist.
  - Checks if the standard `admin` user exists; if not, registers it with a hashed version of `password`.
- Modify the `@app.route('/login')` route:
  - Check the input credentials against the SQLite database using `check_password_hash`.
  - Display user-friendly error banners if the credentials are not found.
- Add a new `@app.route('/register', methods=['GET', 'POST'])` route:
  - **GET**: Renders the new registration page.
  - **POST**: Handles user registration:
    - Checks that the password and confirm password fields match.
    - Checks if the username already exists in the database.
    - Hashes the password and inserts the new user into the database.
    - Redirects to `/login` with a success message.

---

### Frontend Templates

#### [NEW] `templates/register.html`
- Create a beautiful sign-up page matching the existing glassmorphic, deep blue/green AgriVision theme.
- Add input fields for:
  - Username (`username`)
  - Password (`password`)
  - Confirm Password (`confirm_password`)
- Include an error banner for validation errors (e.g. username taken, mismatched passwords).
- Add a link to redirect users to the sign-in page: "Already have an account? **Sign in**".

#### [MODIFY] `templates/login.html`
- Add a success alert box that displays flash messages (e.g. "Registration successful! Please sign in.").
- Add a link under the login button to redirect users to the registration page: "Don't have an account? **Sign up**".

#### [MODIFY] `static/css/style.css`
- Add CSS classes to style the card footers and registration success alerts.

---

## Verification Plan

### Automated/Manual Verification
1. **Database Seeding**: Run `python app.py` and verify that `users.db` is successfully generated and seeded with the default `admin` / `password` account.
2. **Registration Flow**:
   - Navigate to `/register`.
   - Try to sign up with a mismatched password, verify that an error banner is shown.
   - Try to sign up with an existing username (`admin`), verify that a "Username already exists" error banner is shown.
   - Sign up with a new, valid account (e.g., `farmer1` / `secure123`). Verify redirect to the login page and appearance of a success message.
3. **Login Flow**:
   - Try to log in with the new user (`farmer1` / `secure123`), verify successful access to the AgriVision diagnostics dashboard.
   - Verify that logging out and logging back in with either the default `admin` or `farmer1` works flawlessly.
