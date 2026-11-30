
from django import forms
from django.utils import timezone

from .models import Booking


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["booking_date", "address", "notes"]
        widgets = {
            "booking_date": forms.DateInput(
                attrs={"type": "date"}
            ),
            "address": forms.TextInput(
                attrs={"placeholder": "Enter your full address"}
            ),
            "notes": forms.Textarea(
                attrs={
                    "rows": 3,
                    "placeholder": "Any additional instructions (optional)"
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        today = timezone.localdate()

        self.fields["booking_date"].widget.attrs["min"] = (
            today.isoformat()
        )

    def clean_booking_date(self):
        booking_date = self.cleaned_data["booking_date"]

        if booking_date < timezone.localdate():
            raise forms.ValidationError(
                "You cannot select a date in the past."
            )

        return booking_date
