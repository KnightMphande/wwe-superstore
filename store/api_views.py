"""Authenticated REST API views for stores, products, and reviews."""

from rest_framework import status

from rest_framework.authentication import (
    BasicAuthentication,
    SessionAuthentication,
)

from rest_framework.decorators import (
    api_view,
    authentication_classes,
    permission_classes,
)

from rest_framework.permissions import IsAuthenticated

from rest_framework.response import Response

from .models import Product, Review, Store

from .serializers import (
    ProductSerializer,
    ReviewSerializer,
    StoreSerializer,
)

@api_view(["GET"])
@authentication_classes([
    SessionAuthentication,
    BasicAuthentication,
])
@permission_classes([IsAuthenticated])
def api_stores(request):
    """Return all stores and their vendor details."""

    stores = Store.objects.select_related(
        "vendor",
        "vendor__user"
    ).all()

    serializer = StoreSerializer(
        stores,
        many=True
    )

    return Response(serializer.data)


@api_view(["GET"])
@authentication_classes([
    SessionAuthentication,
    BasicAuthentication,
])
@permission_classes([IsAuthenticated])
def api_products(request):
    """Return all products and their store details."""

    products = Product.objects.select_related(
        "store",
        "store__vendor"
    ).all()

    serializer = ProductSerializer(
        products,
        many=True
    )

    return Response(serializer.data)


# Getting the product reviews
@api_view(["GET"])
@authentication_classes([
    SessionAuthentication,
    BasicAuthentication,
])
@permission_classes([IsAuthenticated])
def api_reviews(request):
    """Return all product reviews with buyer details."""

    reviews = Review.objects.select_related(
        "product",
        "buyer",
        "buyer__user"
    ).all()

    serializer = ReviewSerializer(
        reviews,
        many=True
    )

    return Response(serializer.data)	


@api_view(["POST"])
@authentication_classes([
    SessionAuthentication,
    BasicAuthentication,
])
@permission_classes([IsAuthenticated])
def api_create_store(request):
    """Create a store owned by the authenticated vendor."""

    # Only vendor accounts should be able to create stores.
    if not hasattr(request.user, "vendor_profile"):
        return Response(
            {"error": "Only vendors can create stores."},
            status=status.HTTP_403_FORBIDDEN,
        )

    vendor = request.user.vendor_profile

    serializer = StoreSerializer(data=request.data)

    if serializer.is_valid():
        # The vendor comes from the logged-in user rather than request data.
        # This prevents someone from creating a store for another vendor.
        serializer.save(vendor=vendor)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST,
    )


@api_view(["POST"])
@authentication_classes([
    SessionAuthentication,
    BasicAuthentication,
])
@permission_classes([IsAuthenticated])
def api_create_product(request):
    """Create a product in a store owned by the authenticated vendor."""

    # Product creation is limited to vendor accounts.
    if not hasattr(request.user, "vendor_profile"):
        return Response(
            {"error": "Only vendors can create products."},
            status=status.HTTP_403_FORBIDDEN,
        )

    store_id = request.data.get("store_id")

    if not store_id:
        return Response(
            {"error": "A store_id is required."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        store = Store.objects.get(
            pk=store_id,
            vendor=request.user.vendor_profile,
        )
    except (Store.DoesNotExist, ValueError, TypeError):
        return Response(
            {"error": "Select one of your own stores."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    serializer = ProductSerializer(data=request.data)

    if serializer.is_valid():
        # Do not trust a store ID supplied by the client.
        # Products are always attached to the logged-in vendor's store.
        serializer.save(store=store)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST,
    )


@api_view(["GET"])
@authentication_classes([
    SessionAuthentication,
    BasicAuthentication,
])
@permission_classes([IsAuthenticated])
def api_vendor_stores(request, vendor_id):
    """Return all stores belonging to the requested vendor profile."""

    # Return stores belonging to the requested vendor.
    stores = Store.objects.filter(
        vendor_id=vendor_id
    ).select_related(
        "vendor",
        "vendor__user",
    )

    serializer = StoreSerializer(
        stores,
        many=True,
    )

    return Response(serializer.data)


@api_view(["GET"])
@authentication_classes([
    SessionAuthentication,
    BasicAuthentication,
])
@permission_classes([IsAuthenticated])
def api_store_products(request, store_id):
    """Return all products belonging to the requested store."""

    # Return only products that belong to the requested store.
    products = Product.objects.filter(
        store_id=store_id
    ).select_related(
        "store",
        "store__vendor",
    )

    serializer = ProductSerializer(
        products,
        many=True,
    )

    return Response(serializer.data)
