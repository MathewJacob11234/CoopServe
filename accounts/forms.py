
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.validators import RegexValidator

from .models import Profile


phone_validator = RegexValidator(
    regex=r"^[0-9]{10}$",
    message="Enter a valid 10-digit phone number."
)


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=150,
        required=True,
        label="First name"
    )

    last_name = forms.CharField(
        max_length=150,
        required=True,
        label="Last name"
    )

    email = forms.EmailField(required=True)

    role = forms.ChoiceField(
        choices=Profile.ROLE_CHOICES,
        widget=forms.RadioSelect,
        initial=Profile.CUSTOMER
    )

    phone = forms.CharField(
        max_length=10,
        min_length=10,
        required=True,
        strip=False,
        validators=[phone_validator],
        label="Phone number",
        widget=forms.TextInput(attrs={
            "inputmode": "numeric",
            "pattern": "[0-9]{10}",
            "maxlength": "10",
            "autocomplete": "tel",
        })
    )

    city = forms.CharField(
        max_length=100,
        required=True,
        label="City"
    )

    bio = forms.CharField(
        required=False,
        label="About yourself",
        widget=forms.Textarea(attrs={
            "rows": 4,
            "placeholder": "Tell customers about your skills and experience..."
        })
    )

    class Meta:
        model = User
        fields = [
            "username",
            "first_name",
            "last_name",
            "email",
            "role",
            "phone",
            "city",
            "bio",
            "password1",
            "password2",
        ]

    def clean_email(self):
        email = self.cleaned_data["email"]

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "An account with this email already exists."
            )

        return email

    def save(self, commit=True):
        user = super().save(commit=False)

        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]

        if commit:
            user.save()

            selected_role = self.cleaned_data["role"]

            Profile.objects.create(
                user=user,
                role=selected_role,
                is_provider=(selected_role == Profile.PROVIDER),
                phone=self.cleaned_data["phone"],
                city=self.cleaned_data["city"],
                bio=(
                    self.cleaned_data.get("bio", "")
                    if selected_role == Profile.PROVIDER
                    else ""
                ),
            )

        return user


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]
        labels = {
            "first_name": "First name",
            "last_name": "Last name",
            "email": "Email address",
        }

    def clean_email(self):
        email = self.cleaned_data["email"]

        existing = User.objects.filter(
            email__iexact=email
        ).exclude(pk=self.instance.pk)

        if existing.exists():
            raise forms.ValidationError(
                "This email address is already in use."
            )

        return email


class ProfileDetailsForm(forms.ModelForm):
    phone = forms.CharField(
        max_length=10,
        min_length=10,
        required=True,
        strip=False,
        validators=[phone_validator],
        label="Phone number",
        widget=forms.TextInput(attrs={
            "inputmode": "numeric",
            "pattern": "[0-9]{10}",
            "maxlength": "10",
            "autocomplete": "tel",
        })
    )

    class Meta:
        model = Profile
        fields = ["phone", "city", "bio"]
        labels = {
            "phone": "Phone number",
            "city": "City",
            "bio": "About me",
        }
        widgets = {
            "bio": forms.Textarea(attrs={
                "rows": 4,
                "placeholder": "Tell us a little about yourself..."
            })
        }


class ProviderSetupForm(ProfileDetailsForm):
    city = forms.CharField(
        max_length=100,
        required=True,
        label="City"
    )
