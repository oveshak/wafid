from django import forms
from .models import AppointmentSlip, WafidCountry, WafidCity, WafidNationality, WafidPosition

COMMON_INPUT = "form-input w-full bg-white dark:bg-gray-700 text-gray-900 dark:text-white px-4 py-2.5 rounded-lg"
COMMON_SELECT = "form-input form-select w-full bg-white dark:bg-gray-700 text-gray-900 dark:text-white px-4 py-2.5 rounded-lg"

class AppointmentSlipForm(forms.ModelForm):
    # Field for double-entry validation (required by Wafid logic)
    confirm_passport_no = forms.CharField(
        max_length=50,
        required=True,
        widget=forms.TextInput(attrs={
            "class": COMMON_INPUT,
            "placeholder": "Confirm passport number"
        })
    )

    # Checkbox for terms/confirmation
    confirm_terms = forms.BooleanField(
        required=True,
        widget=forms.CheckboxInput(attrs={"class": "form-checkbox h-5 w-5 text-blue-600"})
    )

    class Meta:
        model = AppointmentSlip
        fields = [
            "country", "city","center" ,"referance_by","reffer_by" ,"traveled_country", "visa_type",
            "first_name", "last_name", "dob", "gender", "marital_status", 
            "nationality", "passport_no", "passport_issue_date", 
            "passport_expiry_date", "passport_issue_place",
            "applied_position", "national_id", "email", "phone"
        ]

        widgets = {
            # Foreign Key Dropdowns
            "country": forms.Select(attrs={"class": COMMON_SELECT}),
            "city": forms.Select(attrs={"class": COMMON_SELECT}),
            "center": forms.Select(attrs={"class": COMMON_SELECT}),
            "referance_by":forms.Select(attrs={"class": COMMON_SELECT}),
            "nationality": forms.Select(attrs={"class": COMMON_SELECT}),
            "applied_position": forms.Select(attrs={"class": COMMON_SELECT}),
            
            # Choice Fields
            "traveled_country": forms.Select(attrs={"class": COMMON_SELECT}),
            "visa_type": forms.Select(attrs={"class": COMMON_SELECT}),
            "gender": forms.Select(attrs={"class": COMMON_SELECT}),
            "marital_status": forms.Select(attrs={"class": COMMON_SELECT}),

            # Text Inputs
            "reffer_by": forms.TextInput(attrs={"class": COMMON_INPUT, "placeholder": "Enter reffer by"}),
            "first_name": forms.TextInput(attrs={"class": COMMON_INPUT, "placeholder": "Enter first name"}),
            "last_name": forms.TextInput(attrs={"class": COMMON_INPUT, "placeholder": "Enter last name"}),
            "passport_no": forms.TextInput(attrs={"class": COMMON_INPUT, "placeholder": "Enter passport number"}),
            "passport_issue_place": forms.TextInput(attrs={"class": COMMON_INPUT, "placeholder": "e.g. Dhaka"}),
            "national_id": forms.TextInput(attrs={"class": COMMON_INPUT, "placeholder": "Enter national ID"}),
            "phone": forms.TextInput(attrs={"class": COMMON_INPUT, "placeholder": "+8801XXXXXXXXX"}),
            "email": forms.EmailInput(attrs={"class": COMMON_INPUT, "placeholder": "example@gmail.com"}),

            # Date Inputs (Modern HTML5 Pickers)
            "dob": forms.DateInput(attrs={"class": COMMON_INPUT, "type": "date"}),
            "passport_issue_date": forms.DateInput(attrs={"class": COMMON_INPUT, "type": "date"}),
            "passport_expiry_date": forms.DateInput(attrs={"class": COMMON_INPUT, "type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Optional: You can filter cities based on the country selected via AJAX in the view,
        # but here we ensure the labels in the dropdown look nice.
        self.fields['country'].empty_label = "Select Country"
        self.fields['city'].empty_label = "Select City"
        self.fields['center'].empty_label = "Select Center" 
        self.fields['nationality'].empty_label = "Select Nationality"
        self.fields['applied_position'].empty_label = "Select Position"

    def clean(self):
        cleaned_data = super().clean()
        passport_no = cleaned_data.get("passport_no")
        confirm_passport_no = cleaned_data.get("confirm_passport_no")

        if passport_no and confirm_passport_no:
            if passport_no != confirm_passport_no:
                msg = "Passport numbers do not match."
                self.add_error('confirm_passport_no', msg)
        
        return cleaned_data