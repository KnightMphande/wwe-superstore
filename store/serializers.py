"""REST API serializers for stores, products, and reviews."""

from rest_framework import serializers

from .models import Product, Review, Store


class StoreSerializer(serializers.ModelSerializer):
    """Serialise stores with a readable vendor name."""

    vendor_name = serializers.CharField(
        source="vendor.business_name",
        read_only=True
    )

    class Meta:
        """Configure exposed and read-only store fields."""

        model = Store
        fields = [
            "id",
            "vendor",
            "vendor_name",
            "name",
            "description",
        ]

        read_only_fields = [
            "vendor",
            "vendor_name",
        ]


class ProductSerializer(serializers.ModelSerializer):
    """Serialise products with a readable store name."""

    store_name = serializers.CharField(
        source="store.name",
        read_only=True
    )

    def validate_price(self, value):
        """Reject negative prices before saving an API product."""
        if value < 0:
            raise serializers.ValidationError("Price cannot be negative.")
        return value

    class Meta:
        """Configure exposed and read-only product fields."""

        model = Product
        fields = [
            "id",
            "store",
            "store_name",
            "name",
            "description",
            "price",
            "stock",
            "image",
            "created_at",
        ]

        read_only_fields = [
            "store",
            "store_name",
            "created_at",
        ]


class ReviewSerializer(serializers.ModelSerializer):
    """Serialise reviews with readable buyer and product names."""

    buyer_name = serializers.CharField(
        source="buyer.user.username",
        read_only=True
    )

    product_name = serializers.CharField(
        source="product.name",
        read_only=True
    )

    class Meta:
        """Configure exposed and read-only review fields."""

        model = Review
        fields = [
            "id",
            "product",
            "product_name",
            "buyer",
            "buyer_name",
            "rating",
            "comment",
            "verified_purchase",
            "created_at",
        ]

        read_only_fields = [
            "product_name",
            "buyer_name",
            "verified_purchase",
            "created_at",
        ]
