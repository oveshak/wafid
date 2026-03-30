from django.db import models
from django.contrib.auth.models import AbstractUser, Group

from core import settings


class Agent(models.Model):
    """
    Agent model (created first)
    """
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)

    def __str__(self):
        return self.name


class User(AbstractUser):
    """
    Custom User Model
    """
    email = models.EmailField(unique=True)

    # Each user belongs to ONE agent
    agent = models.ForeignKey(
        Agent,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="users"
    )
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    limit = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    

    # Primary role (comes from Django Group)
    role = models.ForeignKey(
        Group,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="users"
    )

    REQUIRED_FIELDS = ["email"]
    USERNAME_FIELD = "username"

    def __str__(self):
        return self.username





class WafidCountry(models.Model):
    code = models.CharField(max_length=5, help_text="e.g., BD for Bangladesh, ACT for India")
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class WafidCity(models.Model):
    # Cities are linked to countries
    country = models.ForeignKey(WafidCountry, on_delete=models.CASCADE, related_name="cities")
    wafid_id = models.CharField(max_length=30, help_text="The numeric ID used in the Wafid system")
    name = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.name} ({self.country.name})"

class WafidCenter(models.Model):
    POSITION_CHOICES = [(i, str(i)) for i in range(1, 501)]

    country = models.ForeignKey(
        WafidCountry,
        on_delete=models.CASCADE,
        related_name="centers"
    )
    wafid_id = models.CharField(
        max_length=30,
        help_text="The numeric ID used in the Wafid system"
    )
    city = models.ForeignKey(
        WafidCity,
        on_delete=models.CASCADE,
        related_name="citys"
    )
    name = models.CharField(max_length=100)
    price = models.PositiveIntegerField(default=0)
    positions = models.PositiveIntegerField(choices=POSITION_CHOICES, default=1 ,null=True,blank=True)

    def __str__(self):
        return f"{self.name} ({self.country.name} -- ৳{self.price})"



class WafidNationality(models.Model):
    wafid_id = models.CharField(max_length=10, help_text="e.g., 15 for Bangladeshi")
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class WafidPosition(models.Model):
    wafid_id = models.CharField(max_length=10, help_text="e.g., 31 for Labour, 65 for Driver")
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class AppointmentSlip(models.Model):
    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("PROCESSING", "Processing"),
        ("ERROR", "Error"),
        ("DONE", "Done"),
        ("CANCELLED", "Cancelled"),
    ]

    TRAVEL_CHOICES = [
        ("BH", "Bahrain"), 
        ("KW", "Kuwait"), 
        ("OM", "Oman"), 
        ("QA", "Qatar"), 
        ("SA", "Saudi Arabia"), 
        ("UAE", "UAE")
    ]
    
    GENDER_CHOICES = [("male", "Male"), ("female", "Female")]
    MARITAL_CHOICES = [("married", "Married"), ("unmarried", "Single")]
    VISA_CHOICES = [("wv", "Work Visa"), ("fv", "Family Visa"), ("sv", "Study Visa")]

    # Automation Tracking
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default="PENDING", 
        db_index=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    # Location Foreign Keys
    country = models.ForeignKey(WafidCountry, on_delete=models.PROTECT)
    city = models.ForeignKey(WafidCity, on_delete=models.PROTECT)
    center = models.ForeignKey(WafidCenter,  on_delete=models.PROTECT )
    referance_by=models.ForeignKey(User,on_delete=models.SET_NULL ,blank=True,null=True)
    reffer_by=models.CharField(max_length = 150)
    traveled_country = models.CharField(max_length=5, choices=TRAVEL_CHOICES)
    
    # Candidate Foreign Keys
    nationality = models.ForeignKey(WafidNationality, on_delete=models.PROTECT)
    applied_position = models.ForeignKey(WafidPosition, on_delete=models.SET_NULL, null=True, blank=True)

    # Candidate Personal Info
    first_name = models.CharField(max_length=120)
    last_name = models.CharField(max_length=120)
    dob = models.DateField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    marital_status = models.CharField(max_length=15, choices=MARITAL_CHOICES)
    
    # Passport Info
    passport_no = models.CharField(max_length=9,unique=True)
    passport_issue_date = models.DateField()
    passport_expiry_date = models.DateField()
    passport_issue_place = models.CharField(max_length=120)
    
    # Contact & ID
    visa_type = models.CharField(max_length=5, choices=VISA_CHOICES)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    national_id = models.CharField(max_length=50)

    

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.passport_no} [{self.status}]"





class Slip(models.Model):
    # Choices
    SLIP_TYPE_CHOICES = [
        ("URGENT", "URGENT"),
        ("NORMAL", "Normal"),
    ]

    CITY_CHOICES = [
        ("DHAKA", "Dhaka"),
        ("CHITTAGONG", "Chittagong"),
        ("SYLHET", "Sylhet"),
    ]

    CHOICE_CHOICES = [
        ("OPTION1", "Option 1"),
        ("OPTION2", "Option 2"),
    ]

    GCC_COUNTRY_CHOICES = [
        ("ANY", "ANY"),
        ("UAE", "UAE"),
        ("SAUDI", "Saudi Arabia"),
    ]

    GENDER_CHOICES = [
        ("MALE", "Male"),
        ("FEMALE", "Female"),
    ]

    MARITAL_CHOICES = [
        ("SINGLE", "Single"),
        ("MARRIED", "Married"),
    ]

    PASSPORT_VALIDITY_CHOICES = [
        (5, "5 Years"),
        (10, "10 Years"),
    ]

    VISA_TYPE_CHOICES = [
        ("WORK", "Work Visa"),
        ("STUDENT", "Student Visa"),
        ("TOURIST", "Tourist Visa"),
    ]

    APPLIED_POSITION_CHOICES = [
        ("LABOUR", "LABOUR"),
        ("SKILLED", "SKILLED"),
        ("PROFESSIONAL", "PROFESSIONAL"),
    ]
    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("ERROR", "Error"),
        ("DONE", "Done"),
    ]

    # Fields
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="PENDING",
        db_index=True,
    )
    slip_type = models.CharField(max_length=20, choices=SLIP_TYPE_CHOICES, default="URGENT")
    city_id = models.CharField(max_length=30, choices=CITY_CHOICES)
    choice = models.CharField(max_length=30, choices=CHOICE_CHOICES)
    gcc_country = models.CharField(max_length=30, choices=GCC_COUNTRY_CHOICES, default="ANY")

    first_name = models.CharField(max_length=120)
    last_name = models.CharField(max_length=120)
    dob = models.DateField()

    nationality = models.CharField(max_length=80)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    marital_status = models.CharField(max_length=15, choices=MARITAL_CHOICES)
    passport_validity_years = models.IntegerField(choices=PASSPORT_VALIDITY_CHOICES)

    passport_no = models.CharField(max_length=50)
    passport_issue_date = models.DateField()
    passport_issue_place = models.CharField(max_length=120, blank=True, null=True)
    passport_expiry_date = models.DateField()

    visa_type = models.CharField(max_length=20, choices=VISA_TYPE_CHOICES)
    applied_position = models.CharField(max_length=30, choices=APPLIED_POSITION_CHOICES)

    national_id = models.CharField(max_length=40)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=30, blank=True, null=True)
    reference = models.CharField(max_length=150, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.slip_type}"
    
class BankCard(models.Model):
    # Link the card to a user
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name="cards"
    )
    
    card_holder_name = models.CharField(max_length=255)
    card_number = models.CharField(max_length=16) 
    expiry_date = models.CharField(max_length=5)
    cvv = models.CharField(max_length=4)
    
    # The new boolean field
    is_default = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        # Logic to ensure only one card is "default" per user
        if self.is_default:
            BankCard.objects.filter(user=self.user, is_default=True).update(is_default=False)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.card_holder_name} ({'Default' if self.is_default else 'Secondary'})"

from django.utils import timezone



# from django.db import models
# from django.contrib.auth.models import User

class Mybill(models.Model):
    STATUS_CHOICES = (
        ("PENDING", "Pending"),
        ("PAID", "Paid"),
        ("CANCELLED", "Cancelled"),
    )

    PAYMENT_MODE_CHOICES = (
        ("CASH", "Cash"),
        ("BKASH", "Bkash"),
        ("NAGAD", "Nagad"),
        ("BANK", "Bank"),
        ("SYSTEM", "System"),
    )

    bill_id = models.CharField(max_length=50, unique=True, blank=True, null=True)
    bill_from = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="my_bills"
    )
    sliplist = models.ForeignKey(
        AppointmentSlip,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    total_slips = models.PositiveIntegerField(default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    payment_mode = models.CharField(
        max_length=20,
        choices=PAYMENT_MODE_CHOICES,
        default="SYSTEM"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="PENDING"
    )
    created_date = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_date", "-id"]

    def _status_effect(self, status, amount):
        amount = Decimal(amount or 0)
        if status == "PAID":
            return -amount
        return Decimal("0.00")

    def save(self, *args, **kwargs):
        with transaction.atomic():
            old = None
            if self.pk:
                old = Mybill.objects.select_for_update().filter(pk=self.pk).first()

            old_status = old.status if old else None
            old_total_amount = Decimal(old.total_amount or 0) if old else Decimal("0.00")

            if old and old.bill_from_id != self.bill_from_id:
                raise ValidationError("Bill owner cannot be changed after creation.")

            super().save(*args, **kwargs)

            if not self.bill_id:
                self.bill_id = f"BILL-{self.id:05d}"
                super().save(update_fields=["bill_id"])

            if not self.bill_from_id:
                return

            old_effect = self._status_effect(old_status, old_total_amount)
            new_effect = self._status_effect(self.status, self.total_amount)
            delta = new_effect - old_effect

            if delta == 0:
                return

            user = User.objects.select_for_update().get(pk=self.bill_from_id)
            user.balance = Decimal(user.balance) + Decimal(delta)
            user.save(update_fields=["balance"])

            if old and old.status == "PAID" and self.status == "CANCELLED":
                event_type = "BILL_CANCELLED"
                note_text = f"{self.bill_id} cancelled - cash out reversed"
            elif old and old.status == self.status and old.total_amount != self.total_amount:
                event_type = "BILL_ADJUSTMENT"
                note_text = f"{self.bill_id} amount adjusted"
            elif delta < 0:
                event_type = "BILL_PAID"
                note_text = f"{self.bill_id} paid"
            else:
                event_type = "BILL_CANCELLED"
                note_text = f"{self.bill_id} cancelled - cash out reversed"

            BillLedger.objects.create(
                user=self.bill_from,
                bill=self,
                event_type=event_type,
                amount=abs(delta),
                signed_amount=delta,
                payment_mode=self.payment_mode,
                note=note_text,
            )

    def __str__(self):
        return self.bill_id or f"BILL-{self.id}"


class BillLedger(models.Model):
    EVENT_CHOICES = (
        ("BILL_PAID", "Bill Paid"),
        ("BILL_CANCELLED", "Bill Cancelled"),
        ("BILL_ADJUSTMENT", "Bill Adjustment"),
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="bill_ledgers"
    )
    bill = models.ForeignKey(
        Mybill,
        on_delete=models.CASCADE,
        related_name="ledger_entries"
    )
    event_type = models.CharField(max_length=30, choices=EVENT_CHOICES)
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    signed_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    payment_mode = models.CharField(
        max_length=20,
        choices=Mybill.PAYMENT_MODE_CHOICES,
        default="SYSTEM"
    )
    note = models.CharField(max_length=150, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.user.username} - {self.event_type} - {self.amount}"



from decimal import Decimal
from django.db import models, transaction
from django.contrib.auth.models import AbstractUser, Group
from django.core.exceptions import ValidationError

# class Transection(models.Model):
#     PAYMENT_MODE_CHOICES = (
#         ("CASH", "Cash"),
#         ("BKASH", "Bkash"),
#         ("NAGAD", "Nagad"),
#         ("BANK", "Bank"),
#         ("MANUAL", "Manual"),
#     )

#     selected_user = models.ForeignKey(
#         User,
#         on_delete=models.CASCADE,
#         related_name="transections"
#     )
#     amount = models.DecimalField(max_digits=12, decimal_places=2)
#     payment_mode = models.CharField(
#         max_length=20,
#         choices=PAYMENT_MODE_CHOICES,
#         default="CASH",
#         null=True,
#         blank=True

#     )
#     screenshort = models.ImageField(upload_to="transection_ss/", null=True, blank=True)

#     previous_balance = models.DecimalField(
#         max_digits=12,
#         decimal_places=2,
#         default=0,
#         editable=False
#     )
#     new_balance = models.DecimalField(
#         max_digits=12,
#         decimal_places=2,
#         default=0,
#         editable=False
#     )

#     note = models.CharField(max_length=150, blank=True)
#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         ordering = ["-created_at"]

#     def clean(self):
#         if self.amount <= 0:
#             raise ValidationError("Amount must be greater than 0.")

#     def save(self, *args, **kwargs):
#         with transaction.atomic():
#             if not self.pk:
#                 user = User.objects.select_for_update().get(pk=self.selected_user.pk)

#                 self.previous_balance = Decimal(user.balance)
#                 self.new_balance = Decimal(user.balance) + Decimal(self.amount)

#                 user.balance = self.new_balance
#                 user.save(update_fields=["balance"])

#             super().save(*args, **kwargs)

#     def __str__(self):
#         return f"{self.selected_user.username} - {self.amount}"



class Transection(models.Model):
    PAYMENT_MODE_CHOICES = (
        ("CASH", "Cash"),
        ("BKASH", "Bkash"),
        ("NAGAD", "Nagad"),
        ("BANK", "Bank"),
        ("MANUAL", "Manual"),
    )

    selected_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="transections"
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    payment_mode = models.CharField(
        max_length=20,
        choices=PAYMENT_MODE_CHOICES,
        default="CASH"
    )
    screenshort = models.ImageField(upload_to="transection_ss/", null=True, blank=True)

    previous_balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        editable=False
    )
    new_balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        editable=False
    )

    note = models.CharField(max_length=150, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def clean(self):
        if self.amount <= 0:
            raise ValidationError("Amount must be greater than 0.")

    def save(self, *args, **kwargs):
        with transaction.atomic():
            if not self.pk:
                user = User.objects.select_for_update().get(pk=self.selected_user.pk)

                self.previous_balance = Decimal(user.balance)
                self.new_balance = Decimal(user.balance) + Decimal(self.amount)

                user.balance = self.new_balance
                user.save(update_fields=["balance"])

            super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.selected_user.username} - {self.amount}"


from ckeditor.fields import RichTextField

class Article(models.Model):
    title = models.CharField(max_length=200)
    content = RichTextField()

    def __str__(self):
        return self.title






class PaymentSession(models.Model):
    STATUS_CHOICES = [
        ("INIT", "Initialized"),
        ("PAYMENT_PENDING", "Payment Pending"),
        ("SUCCESS", "Success"),
        ("FAILED", "Failed"),
        ("EXPIRED", "Expired"),
    ]

    slip = models.ForeignKey(
        "AppointmentSlip",
        on_delete=models.CASCADE,
        related_name="payment_sessions"
    )

    payment_url = models.URLField(max_length=1000)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="INIT"
    )

    # optional useful metadata
    reference_id = models.CharField(max_length=255, blank=True, null=True)
    response_code = models.CharField(max_length=50, blank=True, null=True)

    # tracking
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # optional debug/logging
    raw_response = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.slip.passport_no} - {self.status}"