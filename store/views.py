"""HTML views for accounts, shopping, orders, reviews, and vendor tools."""

from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import Group, Permission
from django.core.mail import send_mail
from django.db import transaction
from django.db.models.deletion import ProtectedError
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.views.generic import DetailView, ListView
from .functions.reddit import get_reddit_posts

from .forms import (
    BuyerRegistrationForm,
    ProductForm,
    ReviewForm,
    StoreForm,
    VendorRegistrationForm,
)
from .models import (
    BuyerProfile,
    Order,
    OrderItem,
    Product,
    Review,
    Store,
    VendorProfile,
)


# Product pages

class ProductListView(ListView):
    """Display all products grouped consistently by store and product name."""

    model = Product
    template_name = "store/product_list.html"
    context_object_name = "products"

    def get_queryset(self):
        """Return products with their store and vendor in one query."""

        return Product.objects.select_related(
            "store",
            "store__vendor"
        ).order_by("store__name", "name")


class ProductDetailView(DetailView):
    """Display one product together with its buyer reviews."""

    model = Product
    template_name = "store/product_detail.html"
    context_object_name = "product"

    def get_queryset(self):
        """Fetch the product's related store, vendor, and review authors."""

        return Product.objects.select_related(
            "store",
            "store__vendor"
        ).prefetch_related("reviews__buyer__user")


# Set up the permissions used for buyer and vendor accounts

def configure_buyer_group():
    """Create the buyer group if needed and assign buyer permissions."""

    group, _ = Group.objects.get_or_create(name="Buyers")

    # Keep buyer permissions limited to browsing products and managing reviews.
    # Vendors can manage their own store and products.
    permissions = Permission.objects.filter(
        content_type__app_label="store",
        codename__in=[
            "view_product",
            "view_store",
            "add_review",
            "change_review",
            "delete_review",
            "view_review",
        ]
    )

    group.permissions.set(permissions)

    return group


def configure_vendor_group():
    """Create the vendor group if needed and assign vendor permissions."""

    group, _ = Group.objects.get_or_create(name="Vendors")

    permissions = Permission.objects.filter(
        content_type__app_label="store",
        codename__in=[
            "view_product",
            "add_product",
            "change_product",
            "delete_product",
            "view_store",
            "add_store",
            "change_store",
            "delete_store",
        ]
    )

    group.permissions.set(permissions)

    return group


# Registration and login

def buyer_register(request):
    """Register, configure, and sign in a new buyer account."""

    if request.user.is_authenticated:
        return redirect("product-list")

    if request.method == "POST":
        form = BuyerRegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()

            BuyerProfile.objects.create(user=user)

            user.groups.add(configure_buyer_group())

            login(request, user)

            messages.success(
                request,
                "Your buyer account has been created."
            )

            return redirect("product-list")

    else:
        form = BuyerRegistrationForm()

    return render(
        request,
        "store/buyer_register.html",
        {"form": form},
    )


def vendor_register(request):
    """Register, configure, and sign in a new vendor account."""

    if request.user.is_authenticated:
        return redirect("product-list")

    if request.method == "POST":
        form = VendorRegistrationForm(request.POST)

        if form.is_valid():
            business_name = form.cleaned_data["business_name"]

            user = form.save()

            VendorProfile.objects.create(
                user=user,
                business_name=business_name,
            )

            user.groups.add(configure_vendor_group())

            login(request, user)

            messages.success(
                request,
                "Vendor account created. Create your store next."
            )

            return redirect("vendor-dashboard")

    else:
        form = VendorRegistrationForm()

    return render(
        request,
        "store/vendor_register.html",
        {"form": form},
    )


def user_login(request):
    """Authenticate a user and redirect to the product catalogue."""

    if request.user.is_authenticated:
        return redirect("product-list")

    if request.method == "POST":
        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():
            login(request, form.get_user())
            return redirect("product-list")

    else:
        form = AuthenticationForm()

    return render(
        request,
        "store/login.html",
        {"form": form},
    )


@require_POST
def user_logout(request):
    """End the current session and return to the product catalogue."""

    logout(request)
    return redirect("product-list")


# Builds the cart data used by the cart and checkout pages

def build_cart(request):
    """Build display-ready cart items and calculate their total price."""

    cart = request.session.get("cart", {})

    product_ids = list(cart.keys())

    # Fetch the products in one query instead of querying once per cart item.
    products = Product.objects.filter(
        pk__in=product_ids
    ).select_related("store")

    # Drop products removed since the buyer last visited the cart.
    products = list(products)
    available_ids = {str(product.pk) for product in products}
    cleaned_cart = {key: value for key, value in cart.items() if key in available_ids}
    if cleaned_cart != cart:
        request.session["cart"] = cleaned_cart
        request.session.modified = True
    cart = cleaned_cart

    items = []
    total = Decimal("0.00")

    for product in products:
        quantity = int(cart.get(str(product.pk), 0))

        if quantity <= 0:
            continue

        subtotal = product.price * quantity

        items.append({
            "product": product,
            "quantity": quantity,
            "subtotal": subtotal,
        })

        total += subtotal

    return items, total


# Cart actions

@login_required
@require_POST
def add_to_cart(request, product_id):
    """Add an available product to a buyer's session-based cart."""

    if not hasattr(request.user, "buyer_profile"):
        return HttpResponseForbidden(
            "Only buyer accounts can add products to a cart."
        )

    product = get_object_or_404(Product, pk=product_id)

    if product.stock <= 0:
        messages.error(request, "This product is out of stock.")
        return redirect("product-detail", pk=product.pk)

    try:
        quantity = int(request.POST.get("quantity", 1))
    except ValueError:
        quantity = 1

    quantity = max(quantity, 1)

    cart = request.session.get("cart", {})

    key = str(product.pk)

    current_quantity = int(cart.get(key, 0))

    # Do not allow the cart quantity to go above the available stock.
    cart[key] = min(
        current_quantity + quantity,
        product.stock
    )

    request.session["cart"] = cart
    request.session.modified = True

    messages.success(
        request,
        f"{product.name} added to your cart."
    )

    return redirect("cart")


@login_required
def cart_view(request):
    """Display the current buyer's cart."""

    if not hasattr(request.user, "buyer_profile"):
        return HttpResponseForbidden(
            "Only buyer accounts have shopping carts."
        )

    items, total = build_cart(request)

    return render(
        request,
        "store/cart.html",
        {
            "items": items,
            "total": total,
        },
    )


@login_required
@require_POST
def update_cart(request, product_id):
    """Update or remove a product quantity in the buyer's cart."""

    if not hasattr(request.user, "buyer_profile"):
        return HttpResponseForbidden()

    product = get_object_or_404(Product, pk=product_id)

    try:
        quantity = int(request.POST.get("quantity", 1))
    except ValueError:
        quantity = 1

    cart = request.session.get("cart", {})

    key = str(product.pk)

    if quantity <= 0:
        cart.pop(key, None)
    else:
        cart[key] = min(quantity, product.stock)

    request.session["cart"] = cart
    request.session.modified = True

    return redirect("cart")


@login_required
@require_POST
def remove_from_cart(request, product_id):
    """Remove one product from the buyer's cart."""

    if not hasattr(request.user, "buyer_profile"):
        return HttpResponseForbidden()

    cart = request.session.get("cart", {})

    cart.pop(str(product_id), None)

    request.session["cart"] = cart
    request.session.modified = True

    return redirect("cart")


# Checkout

@login_required
@require_POST
def checkout(request):
    """Place an order or explain stock changes while preserving the cart.

    Catch expected failures outside the atomic helper so all order and stock
    changes have rolled back before returning the buyer to the cart.
    """
    try:
        return _place_order(request)
    except Product.DoesNotExist:
        messages.error(request, "A product is no longer available. Remove it from your cart and try again.")
    except ValueError as error:
        messages.error(request, str(error))
    return redirect("cart")


@transaction.atomic
def _place_order(request):
    """Create an order, adjust stock, email an invoice, and empty the cart."""

    if not hasattr(request.user, "buyer_profile"):
        return HttpResponseForbidden(
            "Only buyers can checkout."
        )

    buyer = request.user.buyer_profile

    cart = request.session.get("cart", {})

    if not cart:
        messages.error(request, "Your cart is empty.")
        return redirect("cart")

    order = Order.objects.create(
        buyer=buyer,
        status="Placed",
        total_amount=Decimal("0.00"),
    )

    total = Decimal("0.00")
    invoice_lines = []

    for product_id, quantity in cart.items():
        quantity = int(quantity)

        # Lock the row while the order is being placed so stock stays accurate.
        product = (
            Product.objects
            .select_for_update()
            .get(pk=int(product_id))
        )

        if quantity <= 0:
            continue

        if product.stock < quantity:
            raise ValueError(
                f"Not enough stock for {product.name}."
            )

        # Save the price at checkout time in case the product price changes later.
        purchase_price = product.price
        subtotal = purchase_price * quantity

        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=quantity,
            price=purchase_price,
        )

        product.stock -= quantity
        product.save(update_fields=["stock"])

        total += subtotal

        invoice_lines.append(
            f"{product.name} x {quantity} "
            f"@ R{purchase_price} = R{subtotal}"
        )

    order.total_amount = total
    order.save(update_fields=["total_amount"])

    invoice = "\n".join([
        "WWE SUPERSTORE",
        f"Order #{order.pk}",
        "",
        *invoice_lines,
        "",
        f"TOTAL: R{total}",
    ])

    # Email the invoice when the account has an email address.
    if request.user.email:
        send_mail(
            subject=f"WWE Superstore Invoice #{order.pk}",
            message=invoice,
            from_email=None,
            recipient_list=[request.user.email],
            fail_silently=True,
        )

    request.session["cart"] = {}
    request.session.modified = True

    messages.success(
        request,
        f"Order #{order.pk} placed successfully."
    )

    return redirect(
        "order-detail",
        order_id=order.pk
    )


# Previous orders and order details

@login_required
def order_history(request):
    """Display all previous orders belonging to the logged-in buyer."""

    if not hasattr(request.user, "buyer_profile"):
        return HttpResponseForbidden()

    orders = (
        Order.objects
        .filter(buyer=request.user.buyer_profile)
        .prefetch_related("items__product")
        .order_by("-created_at")
    )

    return render(
        request,
        "store/order_history.html",
        {"orders": orders},
    )


@login_required
def order_detail(request, order_id):
    """Display one order owned by the logged-in buyer."""

    if not hasattr(request.user, "buyer_profile"):
        return HttpResponseForbidden()

    order = get_object_or_404(
        Order.objects.prefetch_related("items__product"),
        pk=order_id,
        buyer=request.user.buyer_profile,
    )

    return render(
        request,
        "store/order_detail.html",
        {"order": order},
    )


# Product reviews

@login_required
def add_review(request, product_id):
    """Create or update a buyer's review and its verification status."""

    if not hasattr(request.user, "buyer_profile"):
        return HttpResponseForbidden(
            "Only buyers can leave reviews."
        )

    buyer = request.user.buyer_profile
    product = get_object_or_404(Product, pk=product_id)

    # Used to mark reviews from buyers who actually ordered the product.
    purchased = OrderItem.objects.filter(
        order__buyer=buyer,
        product=product,
    ).exists()

    # Reuse an existing review so a buyer edits instead of creating duplicates.
    existing_review = Review.objects.filter(
        product=product,
        buyer=buyer,
    ).first()

    if request.method == "POST":
        form = ReviewForm(
            request.POST,
            instance=existing_review,
        )

        if form.is_valid():
            review = form.save(commit=False)

            review.product = product
            review.buyer = buyer
            review.verified_purchase = purchased

            review.save()

            messages.success(
                request,
                "Your review has been saved."
            )

            return redirect(
                "product-detail",
                pk=product.pk
            )

    else:
        form = ReviewForm(instance=existing_review)

    return render(
        request,
        "store/review_form.html",
        {
            "form": form,
            "product": product,
            "verified_purchase": purchased,
        },
    )


# Vendor dashboard

@login_required
def vendor_dashboard(request):
    """Display every store and product owned by the logged-in vendor."""

    if not hasattr(request.user, "vendor_profile"):
        return HttpResponseForbidden(
            "Vendor access only."
        )

    vendor = request.user.vendor_profile

    stores = (
        Store.objects
        .filter(vendor=vendor)
        .prefetch_related("products")
        .order_by("name")
    )

    return render(
        request,
        "store/vendor_dashboard.html",
        {
            "vendor": vendor,
            "stores": stores,
        },
    )


# Store management

@login_required
def store_create(request):
    """Create another store for the logged-in vendor."""

    if not hasattr(request.user, "vendor_profile"):
        return HttpResponseForbidden()

    vendor = request.user.vendor_profile

    if request.method == "POST":
        form = StoreForm(request.POST)

        if form.is_valid():
            store = form.save(commit=False)
            store.vendor = vendor
            store.save()

            return redirect("vendor-dashboard")

    else:
        form = StoreForm()

    return render(
        request,
        "store/store_form.html",
        {
            "form": form,
            "heading": "Create Store",
        },
    )


@login_required
def store_update(request, store_id):
    """Update a store owned by the logged-in vendor."""

    if not hasattr(request.user, "vendor_profile"):
        return HttpResponseForbidden()

    store = get_object_or_404(
        Store,
        pk=store_id,
        vendor=request.user.vendor_profile
    )

    if request.method == "POST":
        form = StoreForm(
            request.POST,
            instance=store
        )

        if form.is_valid():
            form.save()
            return redirect("vendor-dashboard")

    else:
        form = StoreForm(instance=store)

    return render(
        request,
        "store/store_form.html",
        {
            "form": form,
            "heading": "Edit Store",
        },
    )


@login_required
def store_delete(request, store_id):
    """Delete a store owned by the logged-in vendor after confirmation."""

    if not hasattr(request.user, "vendor_profile"):
        return HttpResponseForbidden()

    store = get_object_or_404(
        Store,
        pk=store_id,
        vendor=request.user.vendor_profile
    )

    if request.method == "POST":
        try:
            # Preserve purchase history when any store product has been ordered.
            with transaction.atomic():
                store.delete()
        except ProtectedError:
            messages.error(
                request,
                "This store cannot be deleted because its products appear in existing orders.",
            )
        else:
            messages.success(request, "Store deleted.")

        return redirect("vendor-dashboard")

    return render(
        request,
        "store/store_confirm_delete.html",
        {"store": store},
    )


# Product management

@login_required
def product_create(request, store_id):
    """Create a product inside a selected vendor-owned store."""

    if not hasattr(request.user, "vendor_profile"):
        return HttpResponseForbidden()

    store = get_object_or_404(
        Store,
        pk=store_id,
        vendor=request.user.vendor_profile,
    )

    if request.method == "POST":
        form = ProductForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():
            product = form.save(commit=False)

            product.store = store
            product.save()

            return redirect("vendor-dashboard")

    else:
        form = ProductForm()

    return render(
        request,
        "store/product_form.html",
        {
            "form": form,
            "heading": "Add Product",
        },
    )


@login_required
def product_update(request, product_id):
    """Update a product belonging to one of the vendor's stores."""

    if not hasattr(request.user, "vendor_profile"):
        return HttpResponseForbidden()

    product = get_object_or_404(
        Product,
        pk=product_id,
        store__vendor=request.user.vendor_profile,
    )

    if request.method == "POST":
        form = ProductForm(
            request.POST,
            request.FILES,
            instance=product,
        )

        if form.is_valid():
            form.save()
            return redirect("vendor-dashboard")

    else:
        form = ProductForm(instance=product)

    return render(
        request,
        "store/product_form.html",
        {
            "form": form,
            "heading": "Edit Product",
        },
    )


@login_required
def product_delete(request, product_id):
    """Delete a vendor-owned product unless an order protects it."""

    if not hasattr(request.user, "vendor_profile"):
        return HttpResponseForbidden()

    product = get_object_or_404(
        Product,
        pk=product_id,
        store__vendor=request.user.vendor_profile,
    )

    if request.method == "POST":
        try:
            product.delete()

            messages.success(
                request,
                "Product deleted."
            )

        except ProtectedError:
            messages.error(
                request,
                "This product cannot be deleted because "
                "it appears in an existing order."
            )

        return redirect("vendor-dashboard")

    return render(
        request,
        "store/product_confirm_delete.html",
        {"product": product},
    )


def reddit_feed(request):
    """
    Display recent posts from the WWE subreddit.

    Reddit access is kept inside the helper function so this view
    remains responsible only for preparing the web page.
    """
    posts = get_reddit_posts(
        subreddit="WWE",
        limit=10,
    )

    return render(
        request,
        "store/reddit_feed.html",
        {
            "posts": posts,
        },
    )


@login_required
def vendor_list(request):
    """List vendor profiles as the first step in catalogue browsing."""
    if not (hasattr(request.user, "buyer_profile") or hasattr(request.user, "vendor_profile")):
        return HttpResponseForbidden("Buyer or vendor access required.")
    vendors = VendorProfile.objects.select_related("user").order_by("business_name", "pk")
    return render(request, "store/vendor_list.html", {"vendors": vendors})


@login_required
def store_list(request, vendor_id=None):
    """List all stores or only those belonging to a selected vendor profile."""
    if not (hasattr(request.user, "buyer_profile") or hasattr(request.user, "vendor_profile")):
        return HttpResponseForbidden("Buyer or vendor access required.")
    vendor = get_object_or_404(VendorProfile, pk=vendor_id) if vendor_id is not None else None
    stores = Store.objects.select_related("vendor", "vendor__user").order_by("name", "pk")
    if vendor is not None:
        stores = stores.filter(vendor=vendor)
    return render(request, "store/store_list.html", {"stores": stores, "vendor": vendor})


@login_required
def store_products(request, store_id):
    """Display products belonging to the selected store with catalogue links."""
    if not (hasattr(request.user, "buyer_profile") or hasattr(request.user, "vendor_profile")):
        return HttpResponseForbidden("Buyer or vendor access required.")
    store = get_object_or_404(Store.objects.select_related("vendor"), pk=store_id)
    products = store.products.select_related("store").order_by("name", "pk")
    return render(request, "store/product_list.html", {"products": products, "store": store})


@login_required
def review_list(request):
    """Retrieve reviews directly, including product, store and buyer context."""
    if not (hasattr(request.user, "buyer_profile") or hasattr(request.user, "vendor_profile")):
        return HttpResponseForbidden("Buyer or vendor access required.")
    reviews = Review.objects.select_related("product__store__vendor", "buyer__user").order_by("-created_at", "-pk")
    return render(request, "store/review_list.html", {"reviews": reviews})


@login_required
def review_delete(request, review_id):
    """Allow only the review's buyer to confirm and delete their own review."""
    if not hasattr(request.user, "buyer_profile"):
        return HttpResponseForbidden("Only buyers can delete their own reviews.")
    review = get_object_or_404(Review, pk=review_id, buyer=request.user.buyer_profile)
    if request.method == "POST":
        review.delete()
        messages.success(request, "Your review has been deleted.")
        return redirect("review-list")
    return render(request, "store/review_confirm_delete.html", {"review": review})
