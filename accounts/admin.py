from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from .models import (
    Agent, PaymentSession, User, BankCard, 
    WafidCountry, WafidCity, WafidNationality, 
    WafidPosition, AppointmentSlip,WafidCenter,Transection,Mybill,Article,BillLedger,
)

# --- INLINES ---

class CityInline(admin.TabularInline):
    model = WafidCity
    extra = 1
    fields = ('name', 'wafid_id')

# --- USER & AGENT MANAGEMENT ---

@admin.register(Agent)
class AgentAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "email")
    search_fields = ("name", "email")
    ordering = ("name",)

# @admin.register(User)
# class UserAdmin(BaseUserAdmin):
#     list_display = ("username", "email", "agent", "role", "is_staff","balance","limit")
#     list_filter = ("agent", "role", "is_staff")
#     search_fields = ("username", "email")
#     fieldsets = BaseUserAdmin.fieldsets + (
#         ("Extra Info", {"fields": ("agent", "role","balance","limit")}),
#     )

# @admin.register(User)
# class UserAdmin(admin.ModelAdmin):
#     list_display = ("username", "email", "agent", "role", "is_staff", "balance", "limit")
#     list_filter = ("agent", "role", "is_staff")
#     search_fields = ("username", "email")

#     fieldsets = BaseUserAdmin.fieldsets + (
#         ("Extra Info", {"fields": ("agent", "role", "balance", "limit")}),
#     )

#     add_fieldsets = BaseUserAdmin.add_fieldsets + (
#         ("Extra Info", {"fields": ("email", "agent", "role", "balance", "limit")}),
#     )


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("username", "email", "agent", "role", "is_staff", "balance", "limit")
    list_filter = ("agent", "role", "is_staff")
    search_fields = ("username", "email")

    fieldsets = (
        (None, {"fields": ("username", "password")}),
        ("Personal info", {"fields": ("first_name", "last_name", "email")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser")}),
        ("Important dates", {"fields": ("last_login", "date_joined")}),
        ("Extra Info", {"fields": ("agent", "role", "balance", "limit")}),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("username", "email", "password1", "password2"),
        }),
        ("Extra Info", {
            "fields": ("agent", "role", "balance", "limit"),
        }),
    )
# --- WAFID REFERENCE DATA (REQUIRED FOR AUTOCOMPLETE) ---

@admin.register(WafidCountry)
class CountryAdmin(admin.ModelAdmin):
    list_display = ('name', 'code')
    search_fields = ('name', 'code')
    inlines = [CityInline]


@admin.register(WafidCenter)
class WafidCenterAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "country",
        "wafid_id",
        "price",
        "positions"
    )

    list_filter = (
        "country",
        "city"
    )

    search_fields = (
        "name",
        "wafid_id",
        "country__name",
    )
    list_editable = ('positions',)
    ordering = ("country", "name")

@admin.register(WafidCity)
class CityAdmin(admin.ModelAdmin):
    list_display = ('name', 'country', 'wafid_id')
    list_filter = ('country',)
    search_fields = ('name', 'wafid_id') # Needed for autocomplete

@admin.register(WafidNationality)
class NationalityAdmin(admin.ModelAdmin):
    list_display = ('name', 'wafid_id')
    search_fields = ('name', 'wafid_id') # Needed for autocomplete

@admin.register(WafidPosition)
class PositionAdmin(admin.ModelAdmin):
    list_display = ('name', 'wafid_id')
    search_fields = ('name', 'wafid_id') # Needed for autocomplete

# --- MAIN APPOINTMENT SLIP ---

@admin.register(AppointmentSlip)
class AppointmentSlipAdmin(admin.ModelAdmin):
    # FIXED: Added 'status' to list_display so 'list_editable' works
    list_display = (
        'full_name', 
        'passport_no', 
        'country', 
        'city', 
        'status',          # Physical field for editing
        'colored_status',   # Visual badge
        'created_at'
    )
    
    list_editable = ('status',) # Now valid because 'status' is in list_display
    list_filter = ('status', 'country', 'visa_type', 'created_at')
    search_fields = ('first_name', 'last_name', 'passport_no', 'email')
    readonly_fields = ('created_at',)
    
    autocomplete_fields = ['country', 'city', 'nationality', 'applied_position']

    fieldsets = (
        ("Status & Tracking", {
            "fields": ("status", "created_at"),
        }),
        ("Location Details", {
            "fields": (("country", "city","center","referance_by","reffer_by"), "traveled_country"),
        }),
        ("Candidate Information", {
            "fields": (("first_name", "last_name"), ("dob", "gender", "marital_status"), "nationality"),
        }),
        ("Passport & Visa", {
            "fields": (
                "passport_no", 
                ("passport_issue_date", "passport_expiry_date"), 
                "passport_issue_place", 
                "visa_type", 
                "applied_position"
            ),
        }),
        ("Contact Info", {
            "fields": (("email", "phone"), "national_id"),
        }),
    )

    def full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"

    def colored_status(self, obj):
        colors = {
            'PENDING': '#767676',   
            'PROCESSING': '#17a2b8', 
            'ERROR': '#dc3545',      
            'DONE': '#28a745',       
        }
        return format_html(
            '<span style="background: {}; color: white; padding: 2px 8px; border-radius: 10px; font-size: 10px; text-transform: uppercase;">{}</span>',
            colors.get(obj.status, '#000'),
            obj.status
        )
    colored_status.short_description = "Badge"

# --- PAYMENT ---

@admin.register(BankCard)
class BankCardAdmin(admin.ModelAdmin):
    list_display = ('card_holder_name', 'display_card_number', 'expiry_date', 'is_default', 'user')
    list_filter = ('is_default', 'user')
    search_fields = ('card_holder_name', 'card_number')
    list_editable = ('is_default',)

    def display_card_number(self, obj):
        return f"**** **** **** {obj.card_number[-4:]}"
    display_card_number.short_description = "Card Number"



from django.contrib import admin
from .models import Mybill


@admin.register(Mybill)
class MybillAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "bill_id",
        "bill_from",
        "sliplist",
        "total_slips",
        "total_amount",
        "status",
        "created_date",
    )
    list_filter = (
        "status",
        "created_date",
        "bill_from",
    )
    search_fields = (
        "bill_id",
        "bill_from__username",
        "sliplist__passport_no",
        "sliplist__first_name",
        "sliplist__last_name",
    )
    readonly_fields = (
        "bill_id",
        "created_date",
    )
    ordering = ("-id",)




@admin.register(Transection)
class TransectionAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "selected_user",
        "amount",
        "previous_balance",
        "new_balance",
        "created_at",
    ]
    search_fields = ["selected_user__username"]
    list_filter = ["created_at","selected_user__username"]
    readonly_fields = ["previous_balance", "new_balance", "created_at"]
    autocomplete_fields = ["selected_user"]



@admin.register(Article)
class ArticleAdminForm(admin.ModelAdmin):
    list_display = ("title",)
    search_fields = ("title",)




@admin.register(BillLedger)
class BillLedgerAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "bill", "event_type", "signed_amount", "payment_mode", "created_at")
    list_filter = ("event_type", "payment_mode", "created_at")
    search_fields = ("user__username", "bill__bill_id", "note")








@admin.register(PaymentSession)
class PaymentSessionAdmin(admin.ModelAdmin):
    
    # =============================
    # LIST VIEW (table)
    # =============================
    list_display = (
        "id",
        "slip",
        "payment_url_short",
        "status",
        "reference_id",
        "created_at",
    )

    list_filter = (
        "status",
        "created_at",
    )

    search_fields = (
        "slip__passport_no",
        "payment_url",
        "reference_id",
    )

    ordering = ("-created_at",)

    # =============================
    # DETAIL VIEW (form)
    # =============================
    readonly_fields = (
        "created_at",
        "updated_at",
    )

    fieldsets = (
        ("Basic Info", {
            "fields": (
                "slip",
                "status",
                "payment_url",
            )
        }),
        ("Meta Data", {
            "fields": (
                "reference_id",
                "response_code",
            )
        }),
        ("Debug", {
            "classes": ("collapse",),
            "fields": (
                "raw_response",
            )
        }),
        ("Timestamps", {
            "fields": (
                "created_at",
                "updated_at",
            )
        }),
    )

    # =============================
    # CUSTOM METHODS
    # =============================
    def payment_url_short(self, obj):
        if obj.payment_url:
            return obj.payment_url[:50] + "..."
        return "-"
    
    payment_url_short.short_description = "Payment URL"

