"""Regression coverage for assessor-requested catalogue navigation."""

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import BuyerProfile, Order, OrderItem, Product, Review, Store, VendorProfile


class CatalogueNavigationTests(TestCase):
    """Exercise vendor-to-store-to-product browsing for both account types."""

    def setUp(self):
        """Create two vendors, stores and products plus a reviewing buyer."""
        self.vendor_user = User.objects.create_user(username="nav-vendor")
        self.vendor = VendorProfile.objects.create(user=self.vendor_user, business_name="Main Vendor")
        other_user = User.objects.create_user(username="nav-other-vendor")
        self.other_vendor = VendorProfile.objects.create(user=other_user, business_name="Other Vendor")
        self.store = Store.objects.create(vendor=self.vendor, name="Main Store")
        self.other_store = Store.objects.create(vendor=self.other_vendor, name="Other Store")
        self.product = Product.objects.create(store=self.store, name="Main Product", description="Main", price=10, stock=2)
        self.other_product = Product.objects.create(store=self.other_store, name="Other Product", price=20, stock=2)
        self.buyer_user = User.objects.create_user(username="nav-buyer")
        self.buyer = BuyerProfile.objects.create(user=self.buyer_user)
        self.review = Review.objects.create(buyer=self.buyer, product=self.product, rating=4, comment="Useful review")

    def test_menu_has_direct_entries_for_both_roles(self):
        """Buyers and vendors can access each catalogue from the shared menu."""
        for user in (self.buyer_user, self.vendor_user):
            self.client.force_login(user)
            response = self.client.get(reverse("product-list"))
            for name in ("vendor-list", "store-list", "product-list", "review-list"):
                self.assertContains(response, f'href="{reverse(name)}"')

    def test_both_roles_can_follow_vendor_store_product_journey(self):
        """Each catalogue step shows only resources under the chosen parent."""
        for user in (self.buyer_user, self.vendor_user):
            self.client.force_login(user)
            response = self.client.get(reverse("vendor-list"))
            self.assertContains(response, "Main Vendor")
            self.assertContains(response, "Other Vendor")
            self.assertContains(response, reverse("vendor-store-list", args=[self.vendor.pk]))
            response = self.client.get(reverse("vendor-store-list", args=[self.vendor.pk]))
            self.assertContains(response, "Main Store")
            self.assertNotContains(response, "Other Store")
            self.assertContains(response, reverse("store-products", args=[self.store.pk]))
            response = self.client.get(reverse("store-products", args=[self.store.pk]))
            self.assertContains(response, "Main Product")
            self.assertNotContains(response, "Other Product")
            self.assertContains(response, reverse("product-detail", args=[self.product.pk]))

    def test_store_entry_lists_all_stores(self):
        """The Stores menu leads to a list independently of vendor selection."""
        self.client.force_login(self.buyer_user)
        response = self.client.get(reverse("store-list"))
        self.assertContains(response, "Main Store")
        self.assertContains(response, "Other Store")

    def test_vendor_retrieves_reviews_without_opening_products(self):
        """The Reviews page exposes review text, product, rating and buyer."""
        self.client.force_login(self.vendor_user)
        response = self.client.get(reverse("review-list"))
        self.assertContains(response, "Useful review")
        self.assertContains(response, "Main Product")
        self.assertContains(response, "4/5")
        self.assertContains(response, "nav-buyer")
        self.assertContains(response, "Unverified review")
        self.assertNotContains(response, "Delete Review")

    def test_anonymous_catalogue_requests_redirect_to_login(self):
        """Role-specific directories require a signed-in account."""
        for url in (reverse("vendor-list"), reverse("store-list"), reverse("review-list"),
                    reverse("vendor-store-list", args=[self.vendor.pk]), reverse("store-products", args=[self.store.pk])):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302)
            self.assertIn("login", response.url)

    def test_missing_catalogue_parents_return_404(self):
        """Unknown vendor and store IDs do not produce misleading lists."""
        self.client.force_login(self.buyer_user)
        for name in ("vendor-store-list", "store-products"):
            self.assertEqual(self.client.get(reverse(name, args=[999999])).status_code, 404)

    def test_empty_directories_show_helpful_messages(self):
        """Empty resources are represented by readable pages."""
        self.review.delete()
        self.client.force_login(self.buyer_user)
        self.assertContains(self.client.get(reverse("review-list")), "No reviews available")
        empty_store = Store.objects.create(vendor=self.vendor, name="Empty")
        self.assertContains(self.client.get(reverse("store-products", args=[empty_store.pk])), "No products available")
        empty_user = User.objects.create_user(username="empty-vendor")
        empty_vendor = VendorProfile.objects.create(user=empty_user, business_name="Empty vendor")
        self.assertContains(self.client.get(reverse("vendor-store-list", args=[empty_vendor.pk])), "No stores available")

    def test_review_owner_can_confirm_then_delete(self):
        """GET never deletes; a confirmed owner POST removes the review."""
        self.client.force_login(self.buyer_user)
        url = reverse("review-delete", args=[self.review.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertTrue(Review.objects.filter(pk=self.review.pk).exists())
        response = self.client.post(url)
        self.assertRedirects(response, reverse("review-list"))
        self.assertFalse(Review.objects.filter(pk=self.review.pk).exists())

    def test_other_buyers_and_vendors_cannot_delete_review(self):
        """Known review IDs do not grant ownership or vendor moderation rights."""
        other_user = User.objects.create_user(username="other-buyer")
        BuyerProfile.objects.create(user=other_user)
        self.client.force_login(other_user)
        self.assertEqual(self.client.post(reverse("review-delete", args=[self.review.pk])).status_code, 404)
        self.client.force_login(self.vendor_user)
        self.assertEqual(self.client.post(reverse("review-delete", args=[self.review.pk])).status_code, 403)
        self.assertTrue(Review.objects.filter(pk=self.review.pk).exists())

    def test_review_update_reuses_record_and_derives_verified_purchase(self):
        """Editing a review retains one record and derives verified status."""
        order = Order.objects.create(buyer=self.buyer)
        OrderItem.objects.create(order=order, product=self.product, quantity=1, price=10)
        self.client.force_login(self.buyer_user)
        response = self.client.post(reverse("add-review", args=[self.product.pk]), {"rating": 5, "comment": "Updated review"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Review.objects.count(), 1)
        self.review.refresh_from_db()
        self.assertTrue(self.review.verified_purchase)
        self.assertEqual(self.review.comment, "Updated review")
