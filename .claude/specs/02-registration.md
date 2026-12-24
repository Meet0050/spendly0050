# Spec: User Registration

## Overview

Add public user registration so a visitor can create a Spendly account with a name, email address, and password. The feature builds on the existing SQLite users table and prepares the application for authenticated expense tracking.

## Depends on

Database setup must be complete, including the `users` table and `get_db()` helper.

## Routes

- `GET /register` — display the registration form — public
- `POST /register` — validate and create a user, then redirect to login — public

## Database changes

No database changes. Use the existing `users` table and its unique email constraint.

## Templates

- **Create:** No new templates.
- **Modify:** `templates/register.html` to add the form, validation messages, and accessible field labels.

## Files to change

- `app.py` — implement registration GET/POST handling.
- `templates/register.html` — provide the registration form and feedback.

## Files to create

None.

## New dependencies

No new dependencies. Use Flask request/redirect helpers and Werkzeug password hashing.

## Rules for implementation

- Do not use SQLAlchemy or an ORM.
- Use parameterized SQL queries only.
- Hash passwords with Werkzeug before storing them.
- Validate required name, email, and password fields on the server.
- Normalize email input consistently and reject duplicate addresses.
- Never store or display plaintext passwords.
- Use CSS variables and existing styles; do not hardcode hex values.
- Keep the template extending `base.html`.

## Definition of done

- [ ] `/register` displays an accessible registration form.
- [ ] Valid submissions create one user with a hashed password.
- [ ] Duplicate email addresses show a clear error and do not create a second user.
- [ ] Missing or invalid fields show validation feedback.
- [ ] Successful registration redirects to the login page.
- [ ] Passwords are never stored as plaintext.
- [ ] Existing routes and landing-page behavior remain unchanged.
