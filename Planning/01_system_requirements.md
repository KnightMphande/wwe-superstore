# System Requirements

## Users

The application supports visitors, buyers, vendors, and administrators.

- Visitors can browse products, register, log in, and request a password reset.
- Buyers can browse products, manage a cart, checkout, view their orders, and
  review products.
- Vendors can own multiple stores and create, view, edit, or remove stores and
  products that belong to them.
- Administrators can manage application data through Django's administration
  site.

## Functional requirements

1. Register and authenticate buyer and vendor accounts.
2. Require a unique email address for each account.
3. Allow vendors to manage multiple stores.
4. Allow vendors to manage products only inside their own stores.
5. Display products from all stores to buyers and visitors.
6. Store each buyer's cart in the Django session.
7. Validate requested quantities against available stock.
8. Create an order and order items during checkout.
9. Reduce stock, clear the cart, and email an invoice after checkout.
10. Mark reviews as verified when the buyer previously purchased the product.
11. Allow password recovery through an expiring reset URL.
12. Provide authenticated JSON endpoints for store data.

## Non-functional requirements

- Security: use Django authentication, CSRF protection, permissions, ownership
  checks, password hashing, and expiring reset tokens.
- Data integrity: use database relationships, transactions, protected order
  products, and a unique product-review constraint.
- Usability: provide a default home page, clear navigation, validation messages,
  and a Continue Shopping action from the cart.
- Maintainability: separate models, forms, views, templates, API views, and URL
  configurations, with docstrings for project-owned Python code.
- Reliability: keep checkout atomic and retain historical purchase prices.
