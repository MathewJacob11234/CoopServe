from django import forms
from .models import Service


class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = [
            "title",
            "category",
            "description",
            "price",
            "city",
            "is_active",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4})
        }

    def clean_price(self):
        price = self.cleaned_data["price"]

        if price <= 0:
            raise forms.ValidationError(
                "Price must be greater than zero."
            )

        return price