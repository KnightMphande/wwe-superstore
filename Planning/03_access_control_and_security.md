# Access Control and Data Security

## Authentication

Django's authentication system stores passwords as secure hashes and manages
login sessions. Buyer and vendor registration use `UserCreationForm`, including
password validation. Registration rejects duplicate email addresses without
regard to letter case.

## Authorisation

- Buyer and vendor accounts are assigned separate Django groups.
- `login_required` protects cart, checkout, order, review, and vendor pages.
- Profile checks prevent a vendor from using buyer functions and vice versa.
- Store and product queries include the logged-in vendor, preventing one vendor
  from editing another vendor's data by changing a URL identifier.
- Order queries include the logged-in buyer, preventing access to another
  buyer's order.
- Authenticated API endpoints validate vendor ownership before writing data.

## Data protection

- Django CSRF tokens protect every state-changing HTML form.
- Checkout uses a database transaction and locks product rows while stock is
  updated.
- `PROTECT` prevents products referenced by completed orders from being removed.
- Database credentials are read from environment variables and excluded from
  source control.
- Local databases, virtual environments, generated files, and `.env` files are
  excluded through `.gitignore`.
- Password-reset tokens expire after one hour.

## Deployment boundary

The included settings are intended for coursework development. A production
deployment must disable debug mode, use a private secret key, configure allowed
hosts, use HTTPS, and connect to a real email service.
