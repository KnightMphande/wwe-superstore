"""Forms for account registration and store catalogue management."""

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Product, Review, Store


class UniqueEmailRegistrationMixin:
    """Reject registration when another account already uses the email."""

    def clean_email(self):
        """Return a normalised email address after checking uniqueness."""

        email = self.cleaned_data["email"].strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "An account with this email address already exists."
            )

        return email


class BuyerRegistrationForm(
    UniqueEmailRegistrationMixin,
    UserCreationForm,
):
    """Register a buyer while requiring a unique email address."""

    email = forms.EmailField(required=True)

    class Meta:
        """Configure the user fields shown during buyer registration."""

        model = User
        fields = [
            "username",
            "email",
            "password1",
            "password2",
        ]


class VendorRegistrationForm(
    UniqueEmailRegistrationMixin,
    UserCreationForm,
):
    """Register a vendor and collect its business name."""

    email = forms.EmailField(required=True)
    business_name = forms.CharField(max_length=100)

    class Meta:
        """Configure the user fields shown during vendor registration."""

        model = User
        fields = [
            "username",
            "email",
            "business_name",
            "password1",
            "password2",
        ]


class StoreForm(forms.ModelForm):
    """Create or update a store belonging to the logged-in vendor."""

    class Meta:
        """Expose the editable store fields."""

        model = Store
        fields = ["name", "description"]


class ProductForm(forms.ModelForm):
    """Create or update a product in a vendor-owned store."""

    class Meta:
        """Expose the editable product fields."""

        model = Product
        fields = [
            "name",
            "description",
            "price",
            "stock",
            "image",
        ]


class ReviewForm(forms.ModelForm):
    """Collect a buyer's product rating and written review."""

    class Meta:
        """Expose only the fields buyers are allowed to edit."""

        model = Review
        fields = ["rating", "comment"]
