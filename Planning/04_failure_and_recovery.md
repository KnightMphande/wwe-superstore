# Failure and Recovery Plan

## Invalid user input

Django forms redisplay validation errors without saving invalid data. Duplicate
emails are rejected during registration. Cart quantities are converted to
integers, limited to at least one when adding, and capped at available stock.

## Authentication and permission failures

Unauthenticated users are redirected to login by `login_required`. Authenticated
users with the wrong profile type receive a 403 response. Ownership filters
return a 404 response when a vendor or buyer attempts to access another user's
resource.

## Checkout and stock failures

Checkout runs inside an atomic transaction. Product rows are locked before stock
is changed. If a product has insufficient stock or another checkout error occurs,
the database transaction is rolled back so a partial order is not committed.
Products already used in an order are protected from deletion.

## Email failures

The development configuration prints invoice and password-reset emails to the
terminal. Invoice sending is non-blocking so a temporary email failure does not
discard a successfully placed order. Production monitoring should record failed
emails and retry them through a background task.

## External API failures

The Reddit helper uses a timeout and catches network and invalid-JSON errors. It
returns an empty list so the rest of the store stays available when Reddit is
unreachable.

## Database and application recovery

- Migrations recreate the complete database schema.
- The README documents database creation and migration commands.
- `data_backup.json` can optionally restore demonstration data.
- Error messages explain recoverable actions to the user without exposing
  credentials or internal exception details.
- Source control retains application code and migrations but excludes local
  database files and generated caches.
