# User Interface Layout

## Shared layout

Every page inherits the main navigation from `store/base.html`. The navigation
always links to the product catalogue. It shows registration and login links to
visitors, buyer links to buyers, and the vendor dashboard to vendors. Feedback
messages appear directly below the navigation.

## Visitor and buyer flow

1. The root URL opens the product catalogue.
2. Selecting a product opens its details, stock status, and reviews.
3. A visitor can register as a buyer or vendor or log in.
4. A buyer can add a product to the cart from the product page.
5. The cart shows store, price, quantity, subtotal, and total information.
6. The cart provides both Continue Shopping and Checkout actions.
7. Checkout redirects to an order detail page, while My Orders shows purchase
   history.

## Vendor flow

1. A vendor signs in and opens the Vendor Dashboard.
2. The dashboard displays every store owned by that vendor.
3. Each store card contains edit, delete, and Add Product actions.
4. Products are listed beneath their correct store with edit and delete links.
5. Create Another Store remains available even after the first store exists.

## Responsive and accessible behaviour

- Pages use clear headings and meaningful link text.
- Forms retain Django validation errors next to the relevant inputs.
- Product images scale within the available page width.
- Tables use headings for product, quantity, and order information.
- Destructive operations require confirmation or a POST request.
