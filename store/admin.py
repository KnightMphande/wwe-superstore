"""Register eCommerce models with the Django administration site."""

from django.contrib import admin
from .models import (
    VendorProfile,
    BuyerProfile,
    Store,
    Product,
    Order,
    OrderItem,
    Review,
)


admin.site.register(VendorProfile)
admin.site.register(BuyerProfile)
admin.site.register(Store)
admin.site.register(Product)
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(Review)
