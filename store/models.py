"""Database models for vendors, buyers, stores, products, and orders."""

from django.contrib.auth.models import User
from django.db import models


class VendorProfile(models.Model):
    """Store the business information associated with a vendor account."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,  # deleting vendor profile if user is deleted
        related_name="vendor_profile"
    )
    business_name = models.CharField(max_length=100)

    def __str__(self):
        """Return the vendor's business name."""

        return self.business_name


class BuyerProfile(models.Model):
    """Identify a user account that shops as a buyer."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="buyer_profile"
    )

    def __str__(self):
        """Return the buyer's username."""

        return self.user.username


class Store(models.Model):
    """Represent one of the stores owned by a vendor."""

    vendor = models.ForeignKey(
        VendorProfile,
        on_delete=models.CASCADE,
        related_name="stores"
    )
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        """Return the store name."""

        return self.name


class Product(models.Model):
    """Represent an item offered for sale by a store."""

    store = models.ForeignKey(
        Store,
        on_delete=models.CASCADE,
        related_name="products"
    )
    name = models.CharField(max_length=150)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    image = models.ImageField(upload_to="products/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """Return the product name."""

        return self.name


class Order(models.Model):
    """Record a completed checkout belonging to a buyer."""

    buyer = models.ForeignKey(
        BuyerProfile,
        on_delete=models.CASCADE,
        related_name="orders"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )
    status = models.CharField(
        max_length=20,
        default="Pending"
    )

    def __str__(self):
        """Return a readable order reference."""

        return f"Order #{self.id} - {self.buyer.user.username}"


class OrderItem(models.Model):
    """Record a product, quantity, and purchase price within an order."""

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items"
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="order_items"
    )
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    def __str__(self):
        """Return the quantity and product name."""

        return f"{self.quantity} x {self.product.name}"


class Review(models.Model):
    """Store a buyer's rating and comment for one product."""

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="reviews"
    )
    buyer = models.ForeignKey(
        BuyerProfile,
        on_delete=models.CASCADE,
        related_name="reviews"
    )
    rating = models.PositiveIntegerField(
        choices=[
            (1, "1 Star"),
            (2, "2 Stars"),
            (3, "3 Stars"),
            (4, "4 Stars"),
            (5, "5 Stars"),
        ]
    )
    comment = models.TextField()
    verified_purchase = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        """Prevent a buyer from creating duplicate reviews per product."""

        constraints = [
            models.UniqueConstraint(
                fields=["product", "buyer"],
                name="unique_buyer_product_review"
            )
        ]

    def __str__(self):
        """Return the reviewed product and rating."""

        return f"{self.product.name} - {self.rating}/5"
