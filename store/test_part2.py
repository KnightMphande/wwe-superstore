"""Behaviour tests for the Part 2 API and external Reddit integration."""

from unittest.mock import Mock, patch

import requests
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from .functions.reddit import get_reddit_posts
from .models import BuyerProfile, Product, Review, Store, VendorProfile


class StoreAPITests(TestCase):
    """Verify authentication, resource filtering and vendor-owned writes."""

    def setUp(self):
        """Create two vendors and a buyer with separate catalogue resources."""
        self.client = APIClient()
        self.vendor_user = User.objects.create_user(username="api-vendor", password="ApiPass123!")
        self.vendor = VendorProfile.objects.create(user=self.vendor_user, business_name="Vendor")
        other = User.objects.create_user(username="other-api-vendor")
        self.other_vendor = VendorProfile.objects.create(user=other, business_name="Other")
        self.store = Store.objects.create(vendor=self.vendor, name="Main")
        self.other_store = Store.objects.create(vendor=self.other_vendor, name="Other")
        self.product = Product.objects.create(store=self.store, name="Cap", description="Cap", price=50, stock=3)
        self.other_product = Product.objects.create(store=self.other_store, name="Shirt", price=80, stock=1)
        self.buyer_user = User.objects.create_user(username="api-buyer", password="BuyerPass123!")
        self.buyer = BuyerProfile.objects.create(user=self.buyer_user)
        Review.objects.create(product=self.product, buyer=self.buyer, rating=5, comment="Good")

    def test_anonymous_requests_cannot_read_or_create(self):
        """Every supplied API endpoint requires authentication."""
        urls = [reverse("api-stores"), reverse("api-products"), reverse("api-reviews"),
                reverse("api-vendor-stores", args=[self.vendor.pk]),
                reverse("api-store-products", args=[self.store.pk])]
        for url in urls:
            with self.subTest(url=url):
                self.assertIn(self.client.get(url).status_code, (401, 403))
        for name in ("api-create-store", "api-create-product"):
            self.assertIn(self.client.post(reverse(name), {}, format="json").status_code, (401, 403))

    def test_buyer_and_vendor_can_read_filtered_resources(self):
        """Both roles can retrieve a vendor's stores and a store's products."""
        for user in (self.buyer_user, self.vendor_user):
            self.client.force_authenticate(user=user)
            response = self.client.get(reverse("api-vendor-stores", args=[self.vendor.pk]))
            self.assertEqual(response.status_code, 200)
            self.assertEqual([row["id"] for row in response.data], [self.store.pk])
            response = self.client.get(reverse("api-store-products", args=[self.store.pk]))
            self.assertEqual(response.status_code, 200)
            self.assertEqual([row["id"] for row in response.data], [self.product.pk])

    def test_vendor_can_create_multiple_stores_without_spoofing_owner(self):
        """The API always derives ownership from the authenticated account."""
        self.client.force_authenticate(user=self.vendor_user)
        for name in ("Second", "Third"):
            response = self.client.post(reverse("api-create-store"),
                                        {"name": name, "vendor": self.other_vendor.pk}, format="json")
            self.assertEqual(response.status_code, 201)
            self.assertEqual(response.data["vendor"], self.vendor.pk)
        self.assertEqual(self.vendor.stores.count(), 3)

    def test_vendor_can_create_product_in_own_store(self):
        """A valid product write uses store_id and returns JSON with HTTP 201."""
        self.client.force_authenticate(user=self.vendor_user)
        response = self.client.post(reverse("api-create-product"), {
            "store_id": self.store.pk, "store": self.other_store.pk,
            "name": "Hoodie", "description": "Warm", "price": "200.00", "stock": 4,
        }, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["store"], self.store.pk)

    def test_other_store_and_invalid_store_ids_are_rejected(self):
        """Missing, malformed and foreign store IDs never write products."""
        self.client.force_authenticate(user=self.vendor_user)
        original_count = Product.objects.count()
        for store_id in (None, "invalid", self.other_store.pk, 999999):
            response = self.client.post(reverse("api-create-product"), {
                "store_id": store_id, "name": "Bad", "description": "Test", "price": "1", "stock": 1,
            }, format="json")
            self.assertEqual(response.status_code, 400)
        self.assertEqual(Product.objects.count(), original_count)

    def test_buyer_cannot_create_stores_or_products(self):
        """Buyer authentication does not grant vendor write access."""
        self.client.force_authenticate(user=self.buyer_user)
        for name in ("api-create-store", "api-create-product"):
            self.assertEqual(self.client.post(reverse(name), {}, format="json").status_code, 403)

    def test_invalid_product_fields_are_rejected(self):
        """Invalid prices and stock cannot enter the catalogue through the API."""
        self.client.force_authenticate(user=self.vendor_user)
        for values in ({"price": "-1", "stock": 1}, {"price": "10", "stock": -1}):
            response = self.client.post(reverse("api-create-product"), {
                "store_id": self.store.pk, "name": "Bad", "description": "Test", **values,
            }, format="json")
            self.assertEqual(response.status_code, 400)

    def test_vendor_can_retrieve_reviews(self):
        """Review responses expose the rating and purchase-verification status."""
        self.client.force_authenticate(user=self.vendor_user)
        response = self.client.get(reverse("api-reviews"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["rating"], 5)
        self.assertFalse(response.data[0]["verified_purchase"])

    def test_session_login_authenticates_api_reads(self):
        """A real session login can read API resources without bypassing auth."""
        self.assertTrue(self.client.login(username="api-vendor", password="ApiPass123!"))
        self.assertEqual(self.client.get(reverse("api-stores")).status_code, 200)


    def test_basic_authentication_creates_store_without_session(self):
        """Command-line Basic credentials authenticate an actual vendor write."""
        import base64
        token = base64.b64encode(b"api-vendor:ApiPass123!").decode("ascii")
        self.client.credentials(HTTP_AUTHORIZATION="Basic " + token)
        response = self.client.post(reverse("api-create-store"), {"name": "Basic store"}, format="json")
        self.assertEqual(response.status_code, 201)

    def test_session_write_requires_csrf_token(self):
        """A browser session cannot bypass CSRF protection on API writes."""
        client = APIClient(enforce_csrf_checks=True)
        self.assertTrue(client.login(username="api-vendor", password="ApiPass123!"))
        response = client.post(reverse("api-create-store"), {"name": "CSRF test"}, format="json")
        self.assertEqual(response.status_code, 403)


class RedditIntegrationTests(SimpleTestCase):
    """Test Reddit data flow without depending on network availability."""

    @patch("store.functions.reddit.requests.get")
    def test_helper_sends_headers_and_parses_original_post_link(self, mocked_get):
        """Reddit requests identify the app, set a timeout and parse JSON."""
        mocked_get.return_value = Mock()
        mocked_get.return_value.json.return_value = {"data": {"children": [{"data": {
            "title": "WWE news", "author": "fan", "permalink": "/r/WWE/comments/abc/news/",
        }}]}}
        posts = get_reddit_posts()
        self.assertEqual(posts[0]["title"], "WWE news")
        self.assertEqual(posts[0]["url"], "https://www.reddit.com/r/WWE/comments/abc/news/")
        args, kwargs = mocked_get.call_args
        self.assertEqual(args[0], "https://www.reddit.com/r/WWE/hot.json")
        self.assertIn("User-Agent", kwargs["headers"])
        self.assertEqual(kwargs["timeout"], 10)

    @patch("store.functions.reddit.requests.get")
    def test_network_failure_returns_empty_list(self, mocked_get):
        """A timeout does not propagate into the browser workflow."""
        mocked_get.side_effect = requests.Timeout()
        self.assertEqual(get_reddit_posts(), [])

    @patch("store.functions.reddit.requests.get")
    def test_invalid_json_and_response_shapes_are_handled(self, mocked_get):
        """Unexpected external payloads do not crash the helper."""
        mocked_get.return_value.json.side_effect = ValueError()
        self.assertEqual(get_reddit_posts(), [])
        mocked_get.return_value.json.side_effect = None
        for payload in ([], {"data": None}, {"data": {"children": None}},
                        {"data": {"children": [None, {"data": None}]}}):
            mocked_get.return_value.json.return_value = payload
            self.assertEqual(get_reddit_posts(), [])

    @patch("store.views.get_reddit_posts")
    def test_feed_page_displays_title_author_and_original_link(self, helper):
        """The view passes retrieved posts to the rendered template."""
        helper.return_value = [{"title": "Wrestling update", "author": "fan",
                                "url": "https://www.reddit.com/r/WWE/comments/abc/"}]
        response = self.client.get(reverse("reddit-feed"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Wrestling update")
        self.assertContains(response, "fan")
        self.assertContains(response, "https://www.reddit.com/r/WWE/comments/abc/")

    @patch("store.views.get_reddit_posts", return_value=[])
    def test_feed_page_explains_unavailable_posts(self, helper):
        """Unavailable Reddit data leaves a readable page with feedback."""
        response = self.client.get(reverse("reddit-feed"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "could not be loaded")
