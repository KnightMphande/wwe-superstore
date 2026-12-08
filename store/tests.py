"""Regression tests for the assessor-requested eCommerce corrections."""

from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase
from django.urls import reverse

from .forms import BuyerRegistrationForm, VendorRegistrationForm
from .models import BuyerProfile, Store, VendorProfile


class HomePageTests(TestCase):
    """Verify that a visitor can open the application at its root URL."""

    def test_root_url_loads_product_catalogue(self):
        """The default address should render without requiring a subpath."""

        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "store/product_list.html")


class RegistrationEmailTests(TestCase):
    """Verify that registration email addresses are unique."""

    def setUp(self):
        """Create an existing account used by duplicate-email tests."""

        self.existing_user = User.objects.create_user(
            username="existing",
            email="buyer@example.com",
            password="StrongPass123!",
        )

    def test_buyer_form_rejects_duplicate_email_case_insensitively(self):
        """A buyer cannot reuse an email with different letter casing."""

        form = BuyerRegistrationForm(
            data={
                "username": "second-buyer",
                "email": "BUYER@example.com",
                "password1": "AnotherPass123!",
                "password2": "AnotherPass123!",
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

    def test_vendor_form_rejects_email_used_by_buyer(self):
        """Email uniqueness applies across both account types."""

        form = VendorRegistrationForm(
            data={
                "username": "new-vendor",
                "email": "buyer@example.com",
                "business_name": "New Store Group",
                "password1": "AnotherPass123!",
                "password2": "AnotherPass123!",
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

    def test_unique_email_is_normalised_before_save(self):
        """A new registration stores a trimmed lowercase email address."""

        form = BuyerRegistrationForm(
            data={
                "username": "unique-buyer",
                "email": " Unique@Example.COM ",
                "password1": "AnotherPass123!",
                "password2": "AnotherPass123!",
            }
        )

        self.assertTrue(form.is_valid())
        user = form.save()
        self.assertEqual(user.email, "unique@example.com")


class VendorStoreTests(TestCase):
    """Verify the one-vendor-to-many-stores relationship and views."""

    def setUp(self):
        """Create and sign in a vendor account."""

        self.user = User.objects.create_user(
            username="vendor",
            email="vendor@example.com",
            password="StrongPass123!",
        )
        self.vendor = VendorProfile.objects.create(
            user=self.user,
            business_name="Championship Retail",
        )
        self.client.force_login(self.user)

    def test_vendor_can_own_multiple_stores(self):
        """Two stores can reference the same vendor profile."""

        first = Store.objects.create(
            vendor=self.vendor,
            name="Raw Store",
        )
        second = Store.objects.create(
            vendor=self.vendor,
            name="SmackDown Store",
        )

        self.assertEqual(self.vendor.stores.count(), 2)
        self.assertIn(first, self.vendor.stores.all())
        self.assertIn(second, self.vendor.stores.all())

    def test_vendor_can_create_second_store_through_view(self):
        """The create-store view remains available after the first store."""

        Store.objects.create(
            vendor=self.vendor,
            name="First Store",
        )

        response = self.client.post(
            reverse("store-create"),
            {
                "name": "Second Store",
                "description": "Another vendor storefront.",
            },
        )

        self.assertRedirects(response, reverse("vendor-dashboard"))
        self.assertEqual(self.vendor.stores.count(), 2)

    def test_dashboard_displays_all_vendor_stores(self):
        """The dashboard should render each store owned by the vendor."""

        Store.objects.create(vendor=self.vendor, name="Raw Store")
        Store.objects.create(vendor=self.vendor, name="SmackDown Store")

        response = self.client.get(reverse("vendor-dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Raw Store")
        self.assertContains(response, "SmackDown Store")
        self.assertContains(response, "Create Another Store")

    def test_vendor_cannot_edit_another_vendors_store(self):
        """Store ownership is checked even when a URL ID is known."""

        other_user = User.objects.create_user(
            username="other-vendor",
            email="other@example.com",
            password="StrongPass123!",
        )
        other_vendor = VendorProfile.objects.create(
            user=other_user,
            business_name="Other Business",
        )
        other_store = Store.objects.create(
            vendor=other_vendor,
            name="Private Store",
        )

        response = self.client.get(
            reverse("store-update", args=[other_store.pk])
        )

        self.assertEqual(response.status_code, 404)


class CartNavigationTests(TestCase):
    """Verify that buyers can return to shopping from the cart."""

    def setUp(self):
        """Create and sign in a buyer account."""

        user = User.objects.create_user(
            username="buyer",
            email="cart@example.com",
            password="StrongPass123!",
        )
        BuyerProfile.objects.create(user=user)
        self.client.force_login(user)

    def test_cart_contains_continue_shopping_link(self):
        """The cart should link directly back to the product catalogue."""

        response = self.client.get(reverse("cart"))

        self.assertContains(response, "Continue Shopping")
        self.assertContains(response, reverse("product-list"))


class PasswordResetTests(TestCase):
    """Verify that a unique account receives one password-reset email."""

    def test_password_reset_sends_one_message_for_unique_email(self):
        """Django should produce one reset message for one matching user."""

        User.objects.create_user(
            username="reset-user",
            email="reset@example.com",
            password="StrongPass123!",
        )

        response = self.client.post(
            reverse("password-reset"),
            {"email": "reset@example.com"},
        )

        self.assertRedirects(response, reverse("password-reset-done"))
        self.assertEqual(len(mail.outbox), 1)


class FailureRecoveryTests(TestCase):
    """Exercise checkout rollback and protected store deletion."""

    def setUp(self):
        """Create buyer and vendor accounts with two products."""
        from .models import Product
        self.user = User.objects.create_user(username="recovery-buyer", email="buyer@example.com")
        self.buyer = BuyerProfile.objects.create(user=self.user)
        self.vendor_user = User.objects.create_user(username="recovery-vendor")
        vendor = VendorProfile.objects.create(user=self.vendor_user, business_name="Shop")
        self.store = Store.objects.create(vendor=vendor, name="Shop")
        self.first = Product.objects.create(store=self.store, name="First", price=10, stock=5)
        self.second = Product.objects.create(store=self.store, name="Second", price=20, stock=1)
        self.client.force_login(self.user)

    def test_stock_failure_rolls_back_and_preserves_cart(self):
        """An unavailable second item rolls back the entire purchase."""
        from .models import Order
        cart = {str(self.first.pk): 2, str(self.second.pk): 2}
        session = self.client.session
        session["cart"] = cart
        session.save()
        response = self.client.post(reverse("checkout"), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Not enough stock")
        self.assertFalse(Order.objects.exists())
        self.first.refresh_from_db()
        self.assertEqual(self.first.stock, 5)
        self.assertEqual(self.client.session["cart"], cart)

    def test_deleted_product_is_reported(self):
        """Stale product IDs produce feedback instead of a server error."""
        session = self.client.session
        session["cart"] = {"999999": 1}
        session.save()
        response = self.client.post(reverse("checkout"), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "no longer available")
        self.assertEqual(self.client.session["cart"], {})

    def test_successful_checkout(self):
        """Purchasing updates inventory, clears the cart and emails an invoice."""
        from .models import Order, OrderItem
        session = self.client.session
        session["cart"] = {str(self.first.pk): 2}
        session.save()
        response = self.client.post(reverse("checkout"))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Order.objects.get().total_amount, 20)
        self.assertEqual(OrderItem.objects.get().quantity, 2)
        self.first.refresh_from_db()
        self.assertEqual(self.first.stock, 3)
        self.assertEqual(self.client.session["cart"], {})
        self.assertEqual(len(mail.outbox), 1)

    def test_protected_store_is_preserved(self):
        """A purchased product prevents store deletion with a useful message."""
        from .models import Order, OrderItem
        order = Order.objects.create(buyer=self.buyer)
        OrderItem.objects.create(order=order, product=self.first, quantity=1, price=10)
        self.client.force_login(self.vendor_user)
        response = self.client.post(reverse("store-delete", args=[self.store.pk]), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "cannot be deleted")
        self.assertTrue(Store.objects.filter(pk=self.store.pk).exists())
        self.assertEqual(OrderItem.objects.count(), 1)

    def test_unpurchased_store_can_be_deleted(self):
        """Store deletion remains available when no orders reference stock."""
        self.client.force_login(self.vendor_user)
        response = self.client.post(reverse("store-delete", args=[self.store.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Store.objects.filter(pk=self.store.pk).exists())
