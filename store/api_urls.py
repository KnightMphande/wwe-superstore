"""URL routes for the authenticated JSON API."""

from django.urls import path

from .api_views import (
    api_create_product,
    api_create_store,
    api_products,
    api_reviews,
    api_store_products,
    api_stores,
    api_vendor_stores,
)


# API routes are kept separate from the normal store pages.
# These endpoints return JSON data rather than rendered HTML templates.
urlpatterns = [

    # General read endpoints
    path(
        "stores/",
        api_stores,
        name="api-stores",
    ),

    path(
        "products/",
        api_products,
        name="api-products",
    ),

    path(
        "reviews/",
        api_reviews,
        name="api-reviews",
    ),

    # Only authenticated vendors can create stores and products.
    path(
        "stores/create/",
        api_create_store,
        name="api-create-store",
    ),

    path(
        "products/create/",
        api_create_product,
        name="api-create-product",
    ),

    # Retrieve the stores that belong to a particular vendor.
    path(
        "vendors/<int:vendor_id>/stores/",
        api_vendor_stores,
        name="api-vendor-stores",
    ),

    # Retrieve products from one specific store.
    path(
        "stores/<int:store_id>/products/",
        api_store_products,
        name="api-store-products",
    ),
]
