# eCommerce Part 2: API design

## Resource representation

Use JSON responses with Django REST Framework serializers. A store includes its
ID, vendor profile ID, vendor name, name and description. Products include their
store ID/name, description, decimal price, stock, optional image and creation
time. Reviews include product and buyer IDs/names, rating, comment, purchase
verification and creation time. Passwords, email addresses and authentication
secrets are never serialised. Prices are JSON strings to preserve decimal precision.

## Endpoint plan

| Method | Path | Purpose |
| --- | --- | --- |
| GET | /api/stores/ | List stores |
| GET | /api/products/ | List products |
| GET | /api/reviews/ | Retrieve reviews |
| GET | /api/vendors/{vendor_id}/stores/ | List a vendor profile's stores |
| GET | /api/stores/{store_id}/products/ | List a store's products |
| POST | /api/stores/create/ | Create a store for the signed-in vendor |
| POST | /api/products/create/ | Create a product in a vendor-owned store |

The existing paths are retained for compatibility with Part 1. All endpoints
require authentication. Browsing supports both buyer and vendor accounts.
Writes additionally require a vendor profile and ownership of the target store.
Vendor IDs refer to VendorProfile IDs, not User IDs. Empty filtered collections
return HTTP 200 with an empty JSON list. Valid creation returns 201; invalid input
returns 400; a buyer attempting vendor writes receives 403.

## Authentication and request integrity

Session authentication supports signed-in browser users; session writes require a
CSRF token. HTTP Basic authentication supports command-line clients. Use Basic
only on localhost during development and over HTTPS for any remote deployment.
With SessionAuthentication listed first, unauthenticated requests receive 403.
Ownership fields are read-only: store creation derives the vendor from the
request, and product creation verifies the supplied store_id against that vendor.

## Interaction sequence

See ../ecommerce_part_2_sequence_diagram.pdf for twelve CRUD sequences across
stores, products and reviews. Each page labels its JSON API or browser interface
and actual route. JSON store/product creation is authenticated; browser update
and deletion use existing forms and ownership rules. Review creation, updates
and deletion belong to buyers, while vendors retrieve reviews directly.
Editable sources are in sequence_sources/. Browser directory routes and the
review correction map are described in 06_review_resolution.md and README.md.

## Third-party integration

The WWE subreddit is relevant to the merchandise catalogue. functions/reddit.py
builds the hot.json URL, sends a User-Agent header and a ten-second timeout, and
parses titles, authors and original Reddit permalinks. The browser view supplies
these dictionaries to reddit_feed.html at /reddit/. External errors or malformed
responses produce an empty list and a helpful page rather than a server error.
Reddit may reject a live unauthenticated feed request; mocked integration tests
verify the data flow but do not claim live Reddit availability.
