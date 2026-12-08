"""Browser-facing URL routes for the eCommerce application."""

from django.contrib.auth import views as auth_views
from django.urls import path
from django.urls import reverse_lazy

from .views import (
    ProductDetailView,
    ProductListView,
    add_review,
    add_to_cart,
    buyer_register,
    cart_view,
    checkout,
    order_detail,
    order_history,
    product_create,
    product_delete,
    product_update,
    remove_from_cart,
    store_create,
    store_delete,
    store_update,
    update_cart,
    user_login,
    user_logout,
    vendor_dashboard,
    vendor_register,
    reddit_feed,
    vendor_list, store_list, store_products, review_list, review_delete,
)

urlpatterns = [
    path("vendors/", vendor_list, name="vendor-list"),
    path("vendors/<int:vendor_id>/stores/", store_list, name="vendor-store-list"),
    path("stores/", store_list, name="store-list"),
    path("stores/<int:store_id>/products/", store_products, name="store-products"),
    path("reviews/", review_list, name="review-list"),
    path("reviews/<int:review_id>/delete/", review_delete, name="review-delete"),
    # Products
    path(
        "",
        ProductListView.as_view(),
        name="home",
    ),
    path(
        "products/",
        ProductListView.as_view(),
        name="product-list",
    ),
    path(
        "products/<int:pk>/",
        ProductDetailView.as_view(),
        name="product-detail",
    ),

    # Authentication
    path(
        "register/buyer/",
        buyer_register,
        name="buyer-register",
    ),
    path(
        "register/vendor/",
        vendor_register,
        name="vendor-register",
    ),
    path(
        "login/",
        user_login,
        name="login",
    ),
    path(
        "logout/",
        user_logout,
        name="logout",
    ),

    # Password reset
    path(
        "password-reset/",
        auth_views.PasswordResetView.as_view(
            template_name="store/password_reset_form.html",
            email_template_name="store/password_reset_email.html",
            success_url=reverse_lazy(
                "password-reset-done"
            ),
        ),
        name="password-reset",
    ),
    path(
        "password-reset/done/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="store/password_reset_done.html"
        ),
        name="password-reset-done",
    ),
    path(
        "password-reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="store/password_reset_confirm.html",
            success_url=reverse_lazy(
                "password-reset-complete"
            ),
        ),
        name="password-reset-confirm",
    ),
    path(
        "password-reset/complete/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="store/password_reset_complete.html"
        ),
        name="password-reset-complete",
    ),

    # Cart
    path(
        "cart/",
        cart_view,
        name="cart",
    ),
    path(
        "cart/add/<int:product_id>/",
        add_to_cart,
        name="add-to-cart",
    ),
    path(
        "cart/update/<int:product_id>/",
        update_cart,
        name="update-cart",
    ),
    path(
        "cart/remove/<int:product_id>/",
        remove_from_cart,
        name="remove-from-cart",
    ),
    path(
        "checkout/",
        checkout,
        name="checkout",
    ),

    # Orders
    path(
        "orders/",
        order_history,
        name="order-history",
    ),
    path(
        "orders/<int:order_id>/",
        order_detail,
        name="order-detail",
    ),

    # Reviews
    path(
        "products/<int:product_id>/review/",
        add_review,
        name="add-review",
    ),

    # Vendor dashboard
    path(
        "vendor/",
        vendor_dashboard,
        name="vendor-dashboard",
    ),

    # Store CRUD
    path(
        "vendor/store/create/",
        store_create,
        name="store-create",
    ),
    path(
        "vendor/stores/<int:store_id>/edit/",
        store_update,
        name="store-update",
    ),
    path(
        "vendor/stores/<int:store_id>/delete/",
        store_delete,
        name="store-delete",
    ),

    # Product CRUD
    path(
        "vendor/stores/<int:store_id>/products/create/",
        product_create,
        name="product-create",
    ),
    path(
        "vendor/products/<int:product_id>/edit/",
        product_update,
        name="product-update",
    ),
    path(
        "vendor/products/<int:product_id>/delete/",
        product_delete,
        name="product-delete",
    ),
    path(
        "reddit/",
        reddit_feed,
        name="reddit-feed",
    ),

]
