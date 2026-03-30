from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse

# Updated Imports
from accounts.forms import AppointmentSlipForm
from .models import User, Agent, AppointmentSlip, WafidCity,WafidCenter,Mybill,Article

# --- AUTH VIEWS ---

def root_view(request):
    if request.user.is_authenticated:
        return redirect("home")
    return redirect("login")

# def login_view(request):
#     if request.user.is_authenticated:
#         return redirect("home")
#     if request.method == "POST":
#         username = request.POST.get("username")
#         password = request.POST.get("password")
#         user = authenticate(request, username=username, password=password)
#         if user is not None:
#             login(request, user)
#             messages.success(request, "Welcome back!")
#             return redirect("home")
#         else:
#             messages.error(request, "Invalid username or password")
#     return render(request, "accounts/login.html")


def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "").strip()

        if not username or not password:
            messages.error(request, "Username and password required")
            return render(request, "accounts/login.html")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, "Welcome back!")
            return redirect("home")
        else:
            messages.error(request, "Invalid username or password")

    return render(request, "accounts/login.html")


@login_required(login_url="login")
def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out")
    return redirect("login")




def register_view(request):
    if request.user.is_authenticated:
        return redirect("home")
    agents = Agent.objects.all()
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password1 = request.POST.get("password1")
        password2 = request.POST.get("password2")
        agent_id = request.POST.get("agent")

        if password1 != password2:
            messages.error(request, "Passwords do not match")
            return redirect("register")
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect("register")
        
        agent = Agent.objects.filter(id=agent_id).first()
        User.objects.create_user(
            username=username, email=email, password=password1,
            agent=agent, is_active=True,
        )
        messages.success(request, "Account created successfully. Please login.")
        return redirect("login")
    return render(request, "accounts/register.html", {"agents": agents})



# --- MAIN APPOINTMENT VIEWS ---

# @login_required(login_url="login")
# def home_view(request):
#     return render(request, "accounts/home.html")


# from django.contrib.auth.decorators import login_required
# from django.shortcuts import render

# @login_required(login_url="login")
# def home_view(request):
#     slips = AppointmentSlip.objects.select_related(
#         "city", "center", "referance_by"
#     ).order_by("-created_at")

#     city = request.GET.get("city")
#     center = request.GET.get("center")
#     start_date = request.GET.get("start_date")
#     end_date = request.GET.get("end_date")
#     referance_by = request.GET.get("referance_by")

#     # Admin hole sob slip dekhbe, normal user hole nijer slip dekhbe
#     if not (request.user.is_superuser or request.user.is_staff):
#         slips = slips.filter(referance_by=request.user)

#     # City filter
#     if city:
#         slips = slips.filter(city_id=city)

#     # Center filter
#     if center:
#         slips = slips.filter(center_id=center)

#     # Date filter
#     if start_date:
#         slips = slips.filter(created_at__date__gte=start_date)

#     if end_date:
#         slips = slips.filter(created_at__date__lte=end_date)

#     # Reference by filter (admin use korte parbe)
#     if referance_by:
#         slips = slips.filter(referance_by_id=referance_by)

#     cities = WafidCity.objects.all().order_by("name")

#     if city:
#         centers = WafidCenter.objects.filter(city_id=city).order_by("name")
#     else:
#         centers = WafidCenter.objects.all().order_by("name")

#     # admin hole sob user dekhabe, normal user hole sudhu nijer ta
#     if request.user.is_superuser or request.user.is_staff:
#         users = User.objects.all().order_by("username")
#     else:
#         users = User.objects.filter(id=request.user.id)


#     if not request.session.get('seen_popup', False):
#         # Set the session flag to True, so the popup won't show again
#         request.session['seen_popup'] = True
#         # Add a flag to show the popup in the context
#         show_popup = True
#     else:
#         # If already seen, don't show popup
#         show_popup = False

#     context = {
#         "slips": slips,
#         "cities": cities,
#         "centers": centers,
#         "users": users,
#         "selected_city": city,
#         "selected_center": center,
#         "selected_start_date": start_date,
#         "selected_end_date": end_date,
#         "selected_referance_by": referance_by,
#     }

#     return render(request, "accounts/home.html", context)



from django.contrib.auth.decorators import login_required
from django.shortcuts import render

@login_required(login_url="login")
def home_view(request):
    slips = AppointmentSlip.objects.select_related(
        "city", "center", "referance_by"
    ).order_by("-created_at")

    city = request.GET.get("city")
    center = request.GET.get("center")
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")
    referance_by = request.GET.get("referance_by")

    # Admin hole sob slip dekhbe, normal user hole nijer slip dekhbe
    if not (request.user.is_superuser or request.user.is_staff):
        slips = slips.filter(referance_by=request.user)

    # City filter
    if city:
        slips = slips.filter(city_id=city)

    # Center filter
    if center:
        slips = slips.filter(center_id=center)

    # Date filter
    if start_date:
        slips = slips.filter(created_at__date__gte=start_date)

    if end_date:
        slips = slips.filter(created_at__date__lte=end_date)

    # Reference by filter (admin use korte parbe)
    if referance_by:
        slips = slips.filter(referance_by_id=referance_by)

    cities = WafidCity.objects.all().order_by("name")

    if city:
        centers = WafidCenter.objects.filter(city_id=city).order_by("name")
    else:
        centers = WafidCenter.objects.all().order_by("name")

    # admin hole sob user dekhabe, normal user hole sudhu nijer ta
    if request.user.is_superuser or request.user.is_staff:
        users = User.objects.all().order_by("username")
    else:
        users = User.objects.filter(id=request.user.id)

    # # Popup functionality - check if user has already seen the popup
    # if not request.session.get('seen_popup', False):
    #     # Set the session flag to True, so the popup won't show again
    #     request.session['seen_popup'] = True
    #     # Add a flag to show the popup in the context
    #     show_popup = True
    # else:
    #     # If already seen, don't show popup
    #     show_popup = False
    # Popup functionality - Always show on first login
    # Popup functionality - Always show on first login
    if not request.session.get('seen_popup', False):
        request.session['seen_popup'] = True
        show_popup = True
        
        # Fetch the first Article to use as the popup title and message
        article = Article.objects.first()  # Get the first article (or you can modify this logic)
        if article:
            popup_title = article.title
            popup_message = article.content
        else:
            popup_title = "Welcome to your Dashboard!"
            popup_message = "Thanks for logging in for the first time. Enjoy your experience!"
    else:
        show_popup = False
        popup_title = ""
        popup_message = ""

    context = {
        "slips": slips,
        "cities": cities,
        "centers": centers,
        "users": users,
        "selected_city": city,
        "selected_center": center,
        "selected_start_date": start_date,
        "selected_end_date": end_date,
        "selected_referance_by": referance_by,
        "show_popup": show_popup,  # Flag to show popup
        "popup_title": popup_title,  # Dynamic title from Article
        "popup_message": popup_message,  # Dynamic message from Article
    }

    return render(request, "accounts/home.html", context)



# @login_required(login_url="login")
# def create_view(request):
#     if request.method == "POST":
#         form = AppointmentSlipForm(request.POST)
#         if form.is_valid():
#             form.save()
#             messages.success(request, "Appointment created successfully ✅")
#             # FIX: Change "pending" to "pending_slip" to match your urls.py
#             return redirect("pending_slip") 
#         else:
#             messages.error(request, "Please fix the errors ❌")
#     else:
#         form = AppointmentSlipForm()
#     return render(request, "accounts/create.html", {"form": form})

from django.db import transaction
from decimal import Decimal






from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, redirect

@login_required(login_url="login")
def create_view(request):
    if request.method == "POST":
        form = AppointmentSlipForm(request.POST)

        if form.is_valid():
            try:
                with transaction.atomic():
                    referance_user = form.cleaned_data.get("referance_by")
                    selected_center = form.cleaned_data.get("center")

                    if not referance_user:
                        messages.error(request, "Reference user is required ❌")
                        return render(request, "accounts/create.html", {"form": form})

                    if not selected_center:
                        messages.error(request, "Center is required ❌")
                        return render(request, "accounts/create.html", {"form": form})

                    locked_user = User.objects.select_for_update().get(id=referance_user.id)

                    user_balance = Decimal(str(locked_user.balance or 0))
                    user_limit = Decimal(str(locked_user.limit or 0))
                    center_price = Decimal(str(selected_center.price or 0))

                    remaining_balance = user_balance - center_price

                    if remaining_balance < user_limit:
                        messages.error(
                            request,
                            f"Slip create not allowed. Current balance {user_balance}, center price {center_price}, remaining balance {remaining_balance}, limit {user_limit}. ❌"
                        )
                        return render(request, "accounts/create.html", {"form": form})

                    slip = form.save()

                    bill = Mybill.objects.create(
                        bill_from=locked_user,
                        sliplist=slip,
                        total_slips=1,
                        total_amount=center_price,
                        payment_mode="SYSTEM",
                        status="PAID",
                    )

                    locked_user.refresh_from_db(fields=["balance"])

                    messages.success(
                        request,
                        f"Appointment created successfully ✅ Bill {bill.bill_id} created. Center price {center_price} deducted. New balance: {locked_user.balance}"
                    )
                    return redirect("home")

            except User.DoesNotExist:
                messages.error(request, "Reference user not found ❌")
            except Exception as e:
                messages.error(request, f"Something went wrong: {str(e)} ❌")
        else:
            messages.error(request, "Please fix the errors ❌")
    else:
        form = AppointmentSlipForm()

    return render(request, "accounts/create.html", {"form": form})



# @login_required(login_url="login")
# def create_view(request):
#     if request.method == "POST":
#         form = AppointmentSlipForm(request.POST)

#         if form.is_valid():
#             try:
#                 with transaction.atomic():
#                     referance_user = form.cleaned_data.get("referance_by")
#                     selected_center = form.cleaned_data.get("center")

#                     if not referance_user:
#                         messages.error(request, "Reference user is required ❌")
#                         return render(request, "accounts/create.html", {"form": form})

#                     if not selected_center:
#                         messages.error(request, "Center is required ❌")
#                         return render(request, "accounts/create.html", {"form": form})

#                     locked_user = User.objects.select_for_update().get(id=referance_user.id)

#                     user_balance = Decimal(str(locked_user.balance or 0))
#                     user_limit = Decimal(str(locked_user.limit or 0))
#                     center_price = Decimal(str(selected_center.price or 0))

#                     remaining_balance = user_balance - center_price

#                     if remaining_balance < user_limit:
#                         messages.error(
#                             request,
#                             f"Slip create not allowed. Current balance {user_balance}, center price {center_price}, remaining balance {remaining_balance}, limit {user_limit}. ❌"
#                         )
#                         return render(request, "accounts/create.html", {"form": form})

#                     slip = form.save()

#                     locked_user.balance = remaining_balance
#                     locked_user.save(update_fields=["balance"])

#                     bill = Mybill.objects.create(
#                         bill_from=locked_user,
#                         sliplist=slip,
#                         total_slips=1,
#                         total_amount=center_price,
#                         status="PAID",
#                     )

#                     messages.success(
#                         request,
#                         f"Appointment created successfully ✅ Bill {bill.bill_id} created. Center price {center_price} deducted. New balance: {remaining_balance}"
#                     )
#                     return redirect("home")

#             except User.DoesNotExist:
#                 messages.error(request, "Reference user not found ❌")
#             except Exception as e:
#                 messages.error(request, f"Something went wrong: {str(e)} ❌")
#         else:
#             messages.error(request, "Please fix the errors ❌")
#     else:
#         form = AppointmentSlipForm()

#     return render(request, "accounts/create.html", {"form": form})

# @login_required(login_url="login")
# def pending_view(request):
#     slips = AppointmentSlip.objects.filter(status="PENDING").order_by("-created_at")
#     return render(request, "accounts/pendingslip.html", {"slips": slips})




# @login_required(login_url="login")
# def pending_view(request):

#     slips = AppointmentSlip.objects.filter(status="PENDING").order_by("-created_at")

#     city = request.GET.get("city")
#     center = request.GET.get("center")
#     start_date = request.GET.get("start_date")
#     end_date = request.GET.get("end_date")
#     status = request.GET.get("status")

#     if city:
#         slips = slips.filter(city_id=city)

#     if center:
#         slips = slips.filter(center_id=center)

#     if status:
#         slips = slips.filter(status=status)

#     if start_date:
#         slips = slips.filter(created_at__date__gte=start_date)

#     if end_date:
#         slips = slips.filter(created_at__date__lte=end_date)

#     cities = WafidCity.objects.all()
#     centers = WafidCenter.objects.all()

#     context = {
#         "slips": slips,
#         "cities": cities,
#         "centers": centers,
#     }

#     return render(request, "accounts/pendingslip.html", context)



# from django.contrib.auth.decorators import login_required
# from django.shortcuts import render

# @login_required(login_url="login")
# def pending_view(request):
#     slips = AppointmentSlip.objects.filter(
#         status="PENDING"
#     ).select_related("city", "center").order_by("-created_at")

#     city = request.GET.get("city")
#     start_date = request.GET.get("start_date")
#     end_date = request.GET.get("end_date")

#     if city:
#         slips = slips.filter(city_id=city)

#     if start_date:
#         slips = slips.filter(created_at__date__gte=start_date)

#     if end_date:
#         slips = slips.filter(created_at__date__lte=end_date)

#     cities = WafidCity.objects.all()
#     grouped_centers = []

#     if city:
#         city_centers = WafidCenter.objects.filter(city_id=city).order_by("name")

#         for single_center in city_centers:
#             center_slips = list(slips.filter(center_id=single_center.id))

#             if center_slips:
#                 chunked_rows = [
#                     center_slips[i:i + 18] for i in range(0, len(center_slips), 18)
#                 ]
#             else:
#                 # slip na thakleo center show korbe, tai 1ta empty row
#                 chunked_rows = [[]]

#             grouped_centers.append({
#                 "center": single_center,
#                 "rows": chunked_rows,
#                 "total_slips": len(center_slips),
#                 "extra_rows": max(len(chunked_rows) - 1, 0),
#             })

#     context = {
#         "cities": cities,
#         "grouped_centers": grouped_centers,
#         "selected_city": city,
#         "selected_start_date": start_date,
#         "selected_end_date": end_date,
#         "slot_range": range(18),
#     }
    

#     return render(request, "accounts/pendingslip.html", context)



# @login_required(login_url="login")
# def error_view(request):
#     slips = AppointmentSlip.objects.filter(status="ERROR").order_by("-created_at")
#     return render(request, "accounts/errorslip.html", {"slips": slips})

# @login_required(login_url="login")
# def done_view(request):
#     slips = AppointmentSlip.objects.filter(status="DONE").order_by("-created_at")
#     return render(request, "accounts/doneslip.html", {"slips": slips})



from django.contrib.auth.decorators import login_required
from django.shortcuts import render

@login_required(login_url="login")
def pending_view(request):
    slips = AppointmentSlip.objects.filter(
        status="PENDING"
    ).select_related("city", "center", "referance_by").order_by("created_at")

    city = request.GET.get("city")
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")

    if not (request.user.is_superuser or request.user.is_staff):
        slips = slips.filter(referance_by=request.user)

    if city:
        slips = slips.filter(city_id=city)

    if start_date:
        slips = slips.filter(created_at__date__gte=start_date)

    if end_date:
        slips = slips.filter(created_at__date__lte=end_date)

    cities = WafidCity.objects.all()
    grouped_centers = []

    if city:
        city_centers = WafidCenter.objects.filter(city_id=city).order_by("positions", "name")

        for single_center in city_centers:
            center_slips = list(slips.filter(center_id=single_center.id))

            if center_slips:
                chunked_rows = [
                    center_slips[i:i + 18] for i in range(0, len(center_slips), 18)
                ]
            else:
                chunked_rows = [[]]

            grouped_centers.append({
                "center": single_center,
                "rows": chunked_rows,
                "total_slips": len(center_slips),
                "extra_rows": max(len(chunked_rows) - 1, 0),
            })

    context = {
        "cities": cities,
        "grouped_centers": grouped_centers,
        "selected_city": city,
        "selected_start_date": start_date,
        "selected_end_date": end_date,
        "slot_range": range(18),
    }

    return render(request, "accounts/pendingslip.html", context)


from django.contrib.auth.decorators import login_required
from django.shortcuts import render

@login_required(login_url="login")
def error_view(request):
    slips = AppointmentSlip.objects.filter(
        status="ERROR"
    ).select_related("city", "center", "referance_by").order_by("-created_at")

    city = request.GET.get("city")
    center = request.GET.get("center")
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")

    if not (request.user.is_superuser or request.user.is_staff):
        slips = slips.filter(referance_by=request.user)

    if city:
        slips = slips.filter(city_id=city)

    if center:
        slips = slips.filter(center_id=center)

    if start_date:
        slips = slips.filter(created_at__date__gte=start_date)

    if end_date:
        slips = slips.filter(created_at__date__lte=end_date)

    cities = WafidCity.objects.all().order_by("name")

    if city:
        centers = WafidCenter.objects.filter(city_id=city).order_by("name")
    else:
        centers = WafidCenter.objects.all().order_by("name")

    context = {
        "slips": slips,
        "cities": cities,
        "centers": centers,
        "selected_city": city,
        "selected_center": center,
        "selected_start_date": start_date,
        "selected_end_date": end_date,
        "status_label": "ERROR",
    }

    return render(request, "accounts/errorslip.html", context)


@login_required(login_url="login")
def done_view(request):
    slips = AppointmentSlip.objects.filter(
        status="DONE"
    ).select_related("city", "center", "referance_by").order_by("-created_at")

    city = request.GET.get("city")
    center = request.GET.get("center")
    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")

    if not (request.user.is_superuser or request.user.is_staff):
        slips = slips.filter(referance_by=request.user)

    if city:
        slips = slips.filter(city_id=city)

    if center:
        slips = slips.filter(center_id=center)

    if start_date:
        slips = slips.filter(created_at__date__gte=start_date)

    if end_date:
        slips = slips.filter(created_at__date__lte=end_date)

    cities = WafidCity.objects.all().order_by("name")

    if city:
        centers = WafidCenter.objects.filter(city_id=city).order_by("name")
    else:
        centers = WafidCenter.objects.all().order_by("name")

    context = {
        "slips": slips,
        "cities": cities,
        "centers": centers,
        "selected_city": city,
        "selected_center": center,
        "selected_start_date": start_date,
        "selected_end_date": end_date,
        "status_label": "DONE",
    }

    return render(request, "accounts/doneslip.html", context)

# --- BILLING VIEWS ---

# @login_required(login_url="login")
# def bill_view(request):
#     return render(request, "accounts/mybill.html")

# @login_required(login_url="login")
# def singlebill_view(request):
#     return render(request, "accounts/singlebill.html")


from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404

from .models import Mybill


@login_required(login_url="login")
def bill_view(request):
    bills = Mybill.objects.select_related(
        "bill_from",
        "sliplist",
        "sliplist__city",
        "sliplist__center",
        "sliplist__referance_by"
    ).order_by("-created_date")

    if not (request.user.is_superuser or request.user.is_staff):
        bills = bills.filter(bill_from=request.user)

    context = {
        "bills": bills,
    }
    return render(request, "accounts/mybill.html", context)


@login_required(login_url="login")
def singlebill_view(request, bill_id):
    bill = get_object_or_404(
        Mybill.objects.select_related(
            "bill_from",
            "sliplist",
            "sliplist__city",
            "sliplist__center",
            "sliplist__referance_by"
        ),
        id=bill_id
    )

    if not (request.user.is_superuser or request.user.is_staff):
        if bill.bill_from != request.user:
            return render(
                request,
                "accounts/singlebill.html",
                {
                    "bill": None,
                    "slip": None,
                    "access_denied": True
                }
            )

    slip = bill.sliplist

    context = {
        "bill": bill,
        "slip": slip,
        "access_denied": False,
    }
    return render(request, "accounts/singlebill.html", context)



# --- CITY & CENTER VIEWS ---

# @login_required(login_url="login")
# def city_view(request):
#     return render(request, "accounts/city.html")

# @login_required(login_url="login")
# def singlecity_view(request):
#     return render(request, "accounts/singlecity.html")



from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404

from .models import WafidCity, WafidCenter


@login_required(login_url="login")
def city_view(request):
    cities = (
        WafidCity.objects
        .select_related("country")
        .prefetch_related("citys")
        .all()
        .order_by("name")
    )

    city_data = []
    for city in cities:
        centers = city.citys.all()
        city_data.append({
            "id": city.id,
            "name": city.name,
            "total_medical": centers.count(),
        })

    context = {
        "city_data": city_data
    }
    return render(request, "accounts/city.html", context)


@login_required(login_url="login")
def singlecity_view(request, city_id):
    city = get_object_or_404(
        WafidCity.objects.select_related("country"),
        id=city_id
    )

    centers = (
        WafidCenter.objects
        .filter(city=city)
        .select_related("country", "city")
        .order_by("name")
    )

    context = {
        "city": city,
        "centers": centers,
        "total_centers": centers.count(),
    }
    return render(request, "accounts/singlecity.html", context)




@login_required(login_url="login")
def need_center_view(request):
    return render(request, "accounts/needcenter.html")



from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render

from .models import User


@login_required(login_url="login")
def transection_view(request):
    q = request.GET.get("q", "").strip()
    sort = request.GET.get("sort", "balance_asc")

    users = User.objects.select_related("agent", "role").filter(is_active=True)

    # Agent wise access
    if request.user.is_superuser:
        pass
    elif request.user.agent_id:
        users = users.filter(agent_id=request.user.agent_id)
    else:
        users = users.filter(id=request.user.id)

    if q:
        users = users.filter(
            Q(username__icontains=q) |
            Q(email__icontains=q) |
            Q(agent__name__icontains=q)
        )

    sort_map = {
        "balance_asc": "balance",
        "balance_desc": "-balance",
        "name_asc": "username",
        "name_desc": "-username",
        "limit_asc": "limit",
        "limit_desc": "-limit",
        "newest": "-date_joined",
        "oldest": "date_joined",
    }

    users = users.order_by(sort_map.get(sort, "balance"))

    paginator = Paginator(users, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    params = request.GET.copy()
    if "page" in params:
        params.pop("page")
    querystring = params.urlencode()

    context = {
        "page_obj": page_obj,
        "q": q,
        "sort": sort,
        "querystring": querystring,
    }
    return render(request, "accounts/transection.html", context)


# import csv
# from datetime import timedelta
# from decimal import Decimal, InvalidOperation
# from itertools import zip_longest
# from urllib.parse import urlencode

# from django.contrib import messages
# from django.contrib.auth.decorators import login_required
# from django.core.paginator import Paginator
# from django.http import HttpResponse
# from django.shortcuts import get_object_or_404, redirect, render
# from django.utils import timezone
# from django.utils.text import slugify

# from .models import User, Transection, Mybill, BillLedger


# def build_user_ledger(selected_user):
#     entries = []

#     transactions = (
#         Transection.objects
#         .filter(selected_user=selected_user)
#         .select_related("selected_user")
#         .order_by("created_at", "id")
#     )

#     for tx in transactions:
#         entries.append({
#             "entry_id": f"TX-{tx.id}",
#             "sort_source": 1,
#             "sort_id": tx.id,
#             "created_at": tx.created_at,
#             "source": "TRANSACTION",
#             "status": "SUCCESS",
#             "type": "CASHIN",
#             "category": "TRANSACTION",
#             "payment_mode_code": tx.payment_mode,
#             "payment_mode_label": tx.get_payment_mode_display(),
#             "reference": f"TX-{tx.id:06d}",
#             "details": tx.note or f"Cash in by {selected_user.username}",
#             "attachment_text": "1 Attachment" if tx.screenshort else "—",
#             "attachment_url": tx.screenshort.url if tx.screenshort else "",
#             "amount": Decimal(tx.amount),
#             "signed_amount": Decimal(tx.amount),
#         })

#     bill_ledgers = (
#         BillLedger.objects
#         .filter(user=selected_user)
#         .select_related("bill", "bill__sliplist", "user")
#         .order_by("created_at", "id")
#     )

#     for bl in bill_ledgers:
#         bill = bl.bill
#         ref = bill.bill_id or f"BILL-{bill.id}"
#         slip_ref = ""
#         if getattr(bill, "sliplist", None):
#             slip_ref = str(bill.sliplist)

#         details_parts = [ref]
#         if slip_ref:
#             details_parts.append(slip_ref)
#         if bl.note:
#             details_parts.append(bl.note)

#         entry_type = "CASHIN" if Decimal(bl.signed_amount) > 0 else "CASHOUT"

#         if bl.event_type == "BILL_PAID":
#             category = "BILL_PAID"
#             status = "PAID"
#         elif bl.event_type == "BILL_CANCELLED":
#             category = "BILL_CANCELLED"
#             status = "CANCELLED"
#         else:
#             category = "BILL_ADJUSTMENT"
#             status = "ADJUSTMENT"

#         entries.append({
#             "entry_id": f"BL-{bl.id}",
#             "sort_source": 2,
#             "sort_id": bl.id,
#             "created_at": bl.created_at,
#             "source": "MYBILL",
#             "status": status,
#             "type": entry_type,
#             "category": category,
#             "payment_mode_code": bl.payment_mode,
#             "payment_mode_label": bl.get_payment_mode_display(),
#             "reference": ref,
#             "details": " | ".join(details_parts),
#             "attachment_text": ref,
#             "attachment_url": "",
#             "amount": abs(Decimal(bl.signed_amount)),
#             "signed_amount": Decimal(bl.signed_amount),
#         })

#     # oldest -> newest
#     entries.sort(key=lambda x: (x["created_at"], x["sort_source"], x["sort_id"]))

#     balance = Decimal("0.00")
#     for entry in entries:
#         balance += Decimal(entry["signed_amount"])
#         entry["balance_after"] = balance

#     # newest -> oldest দেখানোর জন্য reverse
#     entries.reverse()
#     return entries


# def filter_user_ledger(entries, request):
#     q = request.GET.get("q", "").strip()
#     duration = request.GET.get("duration", "all")
#     ledger_type = request.GET.get("type", "all")
#     contact = request.GET.get("contact", "all")
#     member = request.GET.get("member", "all")
#     payment_mode = request.GET.get("payment_mode", "all")
#     category = request.GET.get("category", "all")

#     now = timezone.now()
#     filtered = []

#     for entry in entries:
#         match = True

#         if duration == "today":
#             if timezone.localtime(entry["created_at"]).date() != timezone.localtime(now).date():
#                 match = False
#         elif duration == "7days":
#             if entry["created_at"] < now - timedelta(days=7):
#                 match = False
#         elif duration == "30days":
#             if entry["created_at"] < now - timedelta(days=30):
#                 match = False
#         elif duration == "90days":
#             if entry["created_at"] < now - timedelta(days=90):
#                 match = False

#         if ledger_type != "all" and entry["type"] != ledger_type:
#             match = False

#         if contact != "all" and entry["source"] != contact:
#             match = False

#         if member != "all" and entry["status"] != member:
#             match = False

#         if payment_mode != "all" and entry["payment_mode_code"] != payment_mode:
#             match = False

#         if category != "all" and entry["category"] != category:
#             match = False

#         if q:
#             searchable_text = " ".join([
#                 str(entry["details"]),
#                 str(entry["reference"]),
#                 str(entry["payment_mode_label"]),
#                 str(entry["category"]),
#                 str(entry["amount"]),
#             ]).lower()

#             if q.lower() not in searchable_text:
#                 match = False

#         if match:
#             filtered.append(entry)

#     filters = {
#         "q": q,
#         "duration": duration,
#         "ledger_type": ledger_type,
#         "contact": contact,
#         "member": member,
#         "payment_mode": payment_mode,
#         "category": category,
#     }
#     return filtered, filters


# def export_ledger_excel(selected_user, entries):
#     filename = f"{slugify(selected_user.username) or 'user'}_ledger_report.csv"

#     response = HttpResponse(content_type="text/csv")
#     response["Content-Disposition"] = f'attachment; filename="{filename}"'

#     writer = csv.writer(response)
#     writer.writerow([
#         "Date",
#         "Time",
#         "Source",
#         "Status",
#         "Type",
#         "Category",
#         "Payment Mode",
#         "Reference",
#         "Details",
#         "Amount",
#         "Balance After Entry",
#     ])

#     for entry in entries:
#         local_dt = timezone.localtime(entry["created_at"])
#         writer.writerow([
#             local_dt.strftime("%d %b %Y"),
#             local_dt.strftime("%I:%M %p"),
#             entry["source"],
#             entry["status"],
#             entry["type"],
#             entry["category"],
#             entry["payment_mode_label"],
#             entry["reference"],
#             entry["details"],
#             entry["amount"],
#             entry["balance_after"],
#         ])

#     return response


# @login_required(login_url="login")
# def single_transection_view(request, user_id):
#     selected_user = get_object_or_404(User, pk=user_id)

#     if request.method == "POST":
#         action = request.POST.get("action")

#         if action == "bulk_create":
#             amounts = request.POST.getlist("amount[]")
#             notes = request.POST.getlist("note[]")
#             payment_modes = request.POST.getlist("payment_mode[]")

#             created_count = 0

#             for amount_text, note_text, payment_mode_value in zip_longest(
#                 amounts, notes, payment_modes, fillvalue=""
#             ):
#                 amount_text = (amount_text or "").strip()
#                 if not amount_text:
#                     continue

#                 try:
#                     amount = Decimal(amount_text)
#                 except (InvalidOperation, TypeError):
#                     continue

#                 if amount <= 0:
#                     continue

#                 Transection.objects.create(
#                     selected_user=selected_user,
#                     amount=amount,
#                     note=(note_text or "").strip()[:150],
#                     payment_mode=payment_mode_value or "CASH",
#                 )
#                 created_count += 1

#             if created_count:
#                 messages.success(request, f"{created_count} transaction created successfully.")
#             else:
#                 messages.error(request, "No valid transaction row found.")

#             return redirect("singletransection", user_id=selected_user.id)

#         if action == "create_bill":
#             total_amount_text = (request.POST.get("bill_total_amount") or "").strip()
#             total_slips_text = (request.POST.get("bill_total_slips") or "1").strip()
#             bill_status = request.POST.get("bill_status", "PAID")
#             bill_payment_mode = request.POST.get("bill_payment_mode", "SYSTEM")

#             try:
#                 total_amount = Decimal(total_amount_text)
#             except (InvalidOperation, TypeError):
#                 total_amount = Decimal("0.00")

#             try:
#                 total_slips = int(total_slips_text)
#             except (TypeError, ValueError):
#                 total_slips = 1

#             if total_amount <= 0:
#                 messages.error(request, "Bill amount must be greater than 0.")
#                 return redirect("singletransection", user_id=selected_user.id)

#             Mybill.objects.create(
#                 bill_from=selected_user,
#                 total_amount=total_amount,
#                 total_slips=max(total_slips, 1),
#                 payment_mode=bill_payment_mode,
#                 status=bill_status,
#             )
#             messages.success(request, "Bill created successfully.")
#             return redirect("singletransection", user_id=selected_user.id)

#     all_entries = build_user_ledger(selected_user)
#     filtered_entries, active_filters = filter_user_ledger(all_entries, request)

#     # current balance ledger থেকে sync
#     calculated_current_balance = Decimal("0.00")
#     if all_entries:
#         calculated_current_balance = Decimal(all_entries[0]["balance_after"])

#     if Decimal(selected_user.balance) != calculated_current_balance:
#         User.objects.filter(pk=selected_user.pk).update(balance=calculated_current_balance)
#         selected_user.balance = calculated_current_balance

#     if request.GET.get("export") == "excel":
#         return export_ledger_excel(selected_user, filtered_entries)

#     total_cash_in = sum(
#         (entry["amount"] for entry in filtered_entries if entry["type"] == "CASHIN"),
#         Decimal("0.00")
#     )
#     total_cash_out = sum(
#         (entry["amount"] for entry in filtered_entries if entry["type"] == "CASHOUT"),
#         Decimal("0.00")
#     )
#     net_change = total_cash_in - total_cash_out

#     paginator = Paginator(filtered_entries, 20)
#     page_number = request.GET.get("page")
#     page_obj = paginator.get_page(page_number)

#     query_data = request.GET.copy()
#     query_data.pop("page", None)
#     query_data.pop("export", None)
#     querystring = urlencode(query_data, doseq=True)

#     context = {
#         "selected_user": selected_user,
#         "page_obj": page_obj,
#         "querystring": querystring,
#         "total_cash_in": total_cash_in,
#         "total_cash_out": total_cash_out,
#         "net_change": net_change,
#         "current_balance": calculated_current_balance,
#         "q": active_filters["q"],
#         "duration": active_filters["duration"],
#         "ledger_type": active_filters["ledger_type"],
#         "contact": active_filters["contact"],
#         "member": active_filters["member"],
#         "payment_mode": active_filters["payment_mode"],
#         "category": active_filters["category"],
#     }
#     return render(request, "accounts/singletransection.html", context)


import csv
from datetime import timedelta
from decimal import Decimal, InvalidOperation
from itertools import zip_longest
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.text import slugify

from .models import User, Transection, Mybill, BillLedger


def build_user_ledger(selected_user):
    entries = []

    transactions = (
        Transection.objects
        .filter(selected_user=selected_user)
        .select_related("selected_user")
        .order_by("created_at", "id")
    )

    for tx in transactions:
        entries.append({
            "entry_id": f"TX-{tx.id}",
            "sort_source": 1,
            "sort_id": tx.id,
            "created_at": tx.created_at,
            "source": "TRANSACTION",
            "status": "SUCCESS",
            "type": "CASHIN",
            "category": "TRANSACTION",
            "payment_mode_code": tx.payment_mode,
            "payment_mode_label": tx.get_payment_mode_display(),
            "reference": f"TX-{tx.id:06d}",
            "details": tx.note or f"Cash in by {selected_user.username}",
            "attachment_text": "1 Attachment" if tx.screenshort else "—",
            "attachment_url": tx.screenshort.url if tx.screenshort else "",
            "amount": Decimal(tx.amount),
            "signed_amount": Decimal(tx.amount),
        })

    bill_ledgers = (
        BillLedger.objects
        .filter(user=selected_user)
        .select_related("bill", "bill__sliplist", "user")
        .order_by("created_at", "id")
    )

    for bl in bill_ledgers:
        bill = bl.bill
        ref = bill.bill_id or f"BILL-{bill.id}"
        slip_ref = ""
        if getattr(bill, "sliplist", None):
            slip_ref = str(bill.sliplist)

        details_parts = [ref]
        if slip_ref:
            details_parts.append(slip_ref)
        if bl.note:
            details_parts.append(bl.note)

        entry_type = "CASHIN" if Decimal(bl.signed_amount) > 0 else "CASHOUT"

        if bl.event_type == "BILL_PAID":
            category = "BILL_PAID"
            status = "PAID"
        elif bl.event_type == "BILL_CANCELLED":
            category = "BILL_CANCELLED"
            status = "CANCELLED"
        else:
            category = "BILL_ADJUSTMENT"
            status = "ADJUSTMENT"

        entries.append({
            "entry_id": f"BL-{bl.id}",
            "sort_source": 2,
            "sort_id": bl.id,
            "created_at": bl.created_at,
            "source": "MYBILL",
            "status": status,
            "type": entry_type,
            "category": category,
            "payment_mode_code": bl.payment_mode,
            "payment_mode_label": bl.get_payment_mode_display(),
            "reference": ref,
            "details": " | ".join(details_parts),
            "attachment_text": ref,
            "attachment_url": "",
            "amount": abs(Decimal(bl.signed_amount)),
            "signed_amount": Decimal(bl.signed_amount),
        })

    entries.sort(key=lambda x: (x["created_at"], x["sort_source"], x["sort_id"]))

    balance = Decimal("0.00")
    for entry in entries:
        balance += Decimal(entry["signed_amount"])
        entry["balance_after"] = balance

    entries.reverse()
    return entries


def filter_user_ledger(entries, request):
    q = request.GET.get("q", "").strip()
    duration = request.GET.get("duration", "all")
    ledger_type = request.GET.get("type", "all")
    contact = request.GET.get("contact", "all")
    member = request.GET.get("member", "all")
    payment_mode = request.GET.get("payment_mode", "all")
    category = request.GET.get("category", "all")

    now = timezone.now()
    filtered = []

    for entry in entries:
        match = True

        if duration == "today":
            if timezone.localtime(entry["created_at"]).date() != timezone.localtime(now).date():
                match = False
        elif duration == "7days":
            if entry["created_at"] < now - timedelta(days=7):
                match = False
        elif duration == "30days":
            if entry["created_at"] < now - timedelta(days=30):
                match = False
        elif duration == "90days":
            if entry["created_at"] < now - timedelta(days=90):
                match = False

        if ledger_type != "all" and entry["type"] != ledger_type:
            match = False

        if contact != "all" and entry["source"] != contact:
            match = False

        if member != "all" and entry["status"] != member:
            match = False

        if payment_mode != "all" and entry["payment_mode_code"] != payment_mode:
            match = False

        if category != "all" and entry["category"] != category:
            match = False

        if q:
            searchable_text = " ".join([
                str(entry["details"]),
                str(entry["reference"]),
                str(entry["payment_mode_label"]),
                str(entry["category"]),
                str(entry["amount"]),
            ]).lower()
            if q.lower() not in searchable_text:
                match = False

        if match:
            filtered.append(entry)

    filters = {
        "q": q,
        "duration": duration,
        "ledger_type": ledger_type,
        "contact": contact,
        "member": member,
        "payment_mode": payment_mode,
        "category": category,
    }
    return filtered, filters


def export_ledger_excel(selected_user, entries):
    filename = f"{slugify(selected_user.username) or 'user'}_ledger_report.csv"

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'

    writer = csv.writer(response)
    writer.writerow([
        "Date",
        "Time",
        "Source",
        "Status",
        "Type",
        "Category",
        "Payment Mode",
        "Reference",
        "Details",
        "Amount",
        "Balance After Entry",
    ])

    for entry in entries:
        local_dt = timezone.localtime(entry["created_at"])
        writer.writerow([
            local_dt.strftime("%d %b %Y"),
            local_dt.strftime("%I:%M %p"),
            entry["source"],
            entry["status"],
            entry["type"],
            entry["category"],
            entry["payment_mode_label"],
            entry["reference"],
            entry["details"],
            entry["amount"],
            entry["balance_after"],
        ])

    return response


# @login_required(login_url="login")
# def single_transection_view(request, user_id):
#     selected_user = get_object_or_404(User, pk=user_id)

#     # jodi navbar/header e request.user balance dekhano hoy
#     request.user.refresh_from_db(fields=["balance"])

#     if request.method == "POST":
#         action = request.POST.get("action")

#         if action == "bulk_create":
#             row_indexes = request.POST.getlist("row_index[]")
#             amounts = request.POST.getlist("amount[]")
#             notes = request.POST.getlist("note[]")
#             payment_modes = request.POST.getlist("payment_mode[]")

#             created_count = 0

#             for row_index, amount_text, note_text, payment_mode_value in zip_longest(
#                 row_indexes, amounts, notes, payment_modes, fillvalue=""
#             ):
#                 amount_text = (amount_text or "").strip()
#                 if not amount_text:
#                     continue

#                 try:
#                     amount = Decimal(amount_text)
#                 except (InvalidOperation, TypeError):
#                     continue

#                 if amount <= 0:
#                     continue

#                 screenshot_file = None
#                 if row_index not in [None, ""]:
#                     screenshot_file = request.FILES.get(f"screenshort_{row_index}")

#                 Transection.objects.create(
#                     selected_user=selected_user,
#                     amount=amount,
#                     note=(note_text or "").strip()[:150],
#                     payment_mode=payment_mode_value or "CASH",
#                     screenshort=screenshot_file,
#                 )
#                 created_count += 1

#             # MAIN FIX
#             selected_user.refresh_from_db(fields=["balance"])
#             request.user.refresh_from_db(fields=["balance"])

#             if created_count:
#                 messages.success(request, f"{created_count} transaction created successfully.")
#             else:
#                 messages.error(request, "No valid transaction row found.")

#             return redirect("singletransection", user_id=selected_user.id)

#         if action == "create_bill":
#             total_amount_text = (request.POST.get("bill_total_amount") or "").strip()
#             total_slips_text = (request.POST.get("bill_total_slips") or "1").strip()
#             bill_status = request.POST.get("bill_status", "PAID")
#             bill_payment_mode = request.POST.get("bill_payment_mode", "SYSTEM")

#             try:
#                 total_amount = Decimal(total_amount_text)
#             except (InvalidOperation, TypeError):
#                 total_amount = Decimal("0.00")

#             try:
#                 total_slips = int(total_slips_text)
#             except (TypeError, ValueError):
#                 total_slips = 1

#             if total_amount <= 0:
#                 messages.error(request, "Bill amount must be greater than 0.")
#                 return redirect("singletransection", user_id=selected_user.id)

#             Mybill.objects.create(
#                 bill_from=selected_user,
#                 total_amount=total_amount,
#                 total_slips=max(total_slips, 1),
#                 payment_mode=bill_payment_mode,
#                 status=bill_status,
#             )

#             # MAIN FIX
#             selected_user.refresh_from_db(fields=["balance"])
#             request.user.refresh_from_db(fields=["balance"])

#             messages.success(request, "Bill created successfully.")
#             return redirect("singletransection", user_id=selected_user.id)

#     # fresh value niye asha
#     selected_user.refresh_from_db(fields=["balance"])
#     request.user.refresh_from_db(fields=["balance"])

#     all_entries = build_user_ledger(selected_user)
#     filtered_entries, active_filters = filter_user_ledger(all_entries, request)

#     calculated_current_balance = Decimal("0.00")
#     if all_entries:
#         calculated_current_balance = Decimal(all_entries[0]["balance_after"])

#     # balance sync
#     if Decimal(selected_user.balance) != calculated_current_balance:
#         User.objects.filter(pk=selected_user.pk).update(balance=calculated_current_balance)
#         selected_user.refresh_from_db(fields=["balance"])

#     if request.GET.get("export") == "excel":
#         return export_ledger_excel(selected_user, filtered_entries)

#     transaction_cash_in = sum(
#         (entry["amount"] for entry in filtered_entries if entry["source"] == "TRANSACTION"),
#         Decimal("0.00")
#     )

#     paid_cash_out = sum(
#         (entry["amount"] for entry in filtered_entries if entry["category"] == "BILL_PAID"),
#         Decimal("0.00")
#     )

#     cancelled_reversed_amount = sum(
#         (entry["amount"] for entry in filtered_entries if entry["category"] == "BILL_CANCELLED"),
#         Decimal("0.00")
#     )

#     total_cash_in = transaction_cash_in
#     total_cash_out = paid_cash_out - cancelled_reversed_amount
#     if total_cash_out < 0:
#         total_cash_out = Decimal("0.00")

#     net_change = transaction_cash_in + cancelled_reversed_amount - paid_cash_out

#     paginator = Paginator(filtered_entries, 20)
#     page_number = request.GET.get("page")
#     page_obj = paginator.get_page(page_number)

#     query_data = request.GET.copy()
#     query_data.pop("page", None)
#     query_data.pop("export", None)
#     querystring = urlencode(query_data, doseq=True)

#     context = {
#         "selected_user": selected_user,
#         "page_obj": page_obj,
#         "querystring": querystring,
#         "total_cash_in": total_cash_in,
#         "total_cash_out": total_cash_out,
#         "net_change": net_change,
#         "current_balance": selected_user.balance,
#         "q": active_filters["q"],
#         "duration": active_filters["duration"],
#         "ledger_type": active_filters["ledger_type"],
#         "contact": active_filters["contact"],
#         "member": active_filters["member"],
#         "payment_mode": active_filters["payment_mode"],
#         "category": active_filters["category"],
#     }
#     return render(request, "accounts/singletransection.html", context)

@login_required(login_url="login")
def single_transection_view(request, user_id):
    selected_user = get_object_or_404(User, pk=user_id)

    selected_user.refresh_from_db(fields=["balance"])
    request.user.refresh_from_db(fields=["balance"])

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "bulk_create":
            row_indexes = request.POST.getlist("row_index[]")
            amounts = request.POST.getlist("amount[]")
            notes = request.POST.getlist("note[]")
            payment_modes = request.POST.getlist("payment_mode[]")

            created_count = 0

            for row_index, amount_text, note_text, payment_mode_value in zip_longest(
                row_indexes, amounts, notes, payment_modes, fillvalue=""
            ):
                amount_text = (amount_text or "").strip()
                if not amount_text:
                    continue

                try:
                    amount = Decimal(amount_text)
                except (InvalidOperation, TypeError):
                    continue

                if amount <= 0:
                    continue

                screenshot_file = None
                if row_index not in [None, ""]:
                    screenshot_file = request.FILES.get(f"screenshort_{row_index}")

                Transection.objects.create(
                    selected_user=selected_user,
                    amount=amount,
                    note=(note_text or "").strip()[:150],
                    payment_mode=payment_mode_value or "CASH",
                    screenshort=screenshot_file,
                )
                created_count += 1

            selected_user.refresh_from_db(fields=["balance"])
            request.user.refresh_from_db(fields=["balance"])

            if created_count:
                messages.success(request, f"{created_count} transaction created successfully.")
            else:
                messages.error(request, "No valid transaction row found.")

            return redirect("singletransection", user_id=selected_user.id)

        if action == "create_bill":
            total_amount_text = (request.POST.get("bill_total_amount") or "").strip()
            total_slips_text = (request.POST.get("bill_total_slips") or "1").strip()
            bill_status = request.POST.get("bill_status", "PAID")
            bill_payment_mode = request.POST.get("bill_payment_mode", "SYSTEM")

            try:
                total_amount = Decimal(total_amount_text)
            except (InvalidOperation, TypeError):
                total_amount = Decimal("0.00")

            try:
                total_slips = int(total_slips_text)
            except (TypeError, ValueError):
                total_slips = 1

            if total_amount <= 0:
                messages.error(request, "Bill amount must be greater than 0.")
                return redirect("singletransection", user_id=selected_user.id)

            Mybill.objects.create(
                bill_from=selected_user,
                total_amount=total_amount,
                total_slips=max(total_slips, 1),
                payment_mode=bill_payment_mode,
                status=bill_status,
            )

            selected_user.refresh_from_db(fields=["balance"])
            request.user.refresh_from_db(fields=["balance"])

            messages.success(request, "Bill created successfully.")
            return redirect("singletransection", user_id=selected_user.id)

    selected_user.refresh_from_db(fields=["balance"])
    request.user.refresh_from_db(fields=["balance"])

    all_entries = build_user_ledger(selected_user)
    filtered_entries, active_filters = filter_user_ledger(all_entries, request)

    if request.GET.get("export") == "excel":
        return export_ledger_excel(selected_user, filtered_entries)

    transaction_cash_in = sum(
        (entry["amount"] for entry in filtered_entries if entry["source"] == "TRANSACTION"),
        Decimal("0.00")
    )

    paid_cash_out = sum(
        (entry["amount"] for entry in filtered_entries if entry["category"] == "BILL_PAID"),
        Decimal("0.00")
    )

    cancelled_reversed_amount = sum(
        (entry["amount"] for entry in filtered_entries if entry["category"] == "BILL_CANCELLED"),
        Decimal("0.00")
    )

    total_cash_in = transaction_cash_in
    total_cash_out = paid_cash_out - cancelled_reversed_amount
    if total_cash_out < 0:
        total_cash_out = Decimal("0.00")

    net_change = transaction_cash_in + cancelled_reversed_amount - paid_cash_out

    paginator = Paginator(filtered_entries, 20)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    query_data = request.GET.copy()
    query_data.pop("page", None)
    query_data.pop("export", None)
    querystring = urlencode(query_data, doseq=True)

    context = {
        "selected_user": selected_user,
        "page_obj": page_obj,
        "querystring": querystring,
        "total_cash_in": total_cash_in,
        "total_cash_out": total_cash_out,
        "net_change": net_change,
        "current_balance": selected_user.balance,
        "q": active_filters["q"],
        "duration": active_filters["duration"],
        "ledger_type": active_filters["ledger_type"],
        "contact": active_filters["contact"],
        "member": active_filters["member"],
        "payment_mode": active_filters["payment_mode"],
        "category": active_filters["category"],
    }
    return render(request, "accounts/singletransection.html", context)




# --- AJAX UTILITY ---

def load_cities(request):
    """
    Used for AJAX to filter cities based on selected country in create_view
    """
    country_id = request.GET.get('country')
    cities = WafidCity.objects.filter(country_id=country_id).order_by('name')
    return JsonResponse(list(cities.values('id', 'name')), safe=False)

def load_cities(request):
    country_id = request.GET.get('country')
    cities = WafidCity.objects.filter(country_id=country_id).order_by('name')
    return JsonResponse(list(cities.values('id', 'name')), safe=False)

def load_centers(request):
    """
    Used for AJAX to filter centers based on selected city
    """
    city_id = request.GET.get('city')
    centers = WafidCenter.objects.filter(city_id=city_id).order_by('name')
    return JsonResponse(list(centers.values('id', 'name','price')), safe=False)



# def cancel_slip(request, slip_id):
#     # Get the slip object
#     slip = get_object_or_404(AppointmentSlip, id=slip_id)
    
#     if slip.status == "CANCELLED":
#         messages.error(request, "This slip has already been cancelled.")
#         return redirect('some-view')  # Redirect to a page (e.g., list of slips)

#     # Update the slip status to CANCELLED
#     slip.status = "CANCELLED"
#     slip.save()

#     # Get or create the related bill for the slip
#     mybill = Mybill.objects.filter(sliplist=slip).first()
#     if mybill:
#         mybill.status = "CANCELLED"
#         mybill.save()

#         # Add the bill amount to the user's balance
#         user = slip.referance_by  # The user who created the slip
#         if user:
#             user.balance += mybill.total_amount
#             user.save()

#         messages.success(request, f"Slip {slip.passport_no} has been cancelled, and the bill amount has been added to the user's balance.")

#     return redirect('some-view')  # Redirect to a page (e.g., list of slips)
# from django.http import JsonResponse
# from django.shortcuts import get_object_or_404
# from django.contrib.auth.decorators import login_required
# from django.views.decorators.http import require_POST
# from .models import AppointmentSlip, Mybill

# @login_required(login_url="login")
# @require_POST
# def cancel_slip(request, slip_id):
#     print("cancel_slip view hit")
#     print("slip_id =", slip_id)
#     print("method =", request.method)
#     print("user =", request.user)

#     slip = get_object_or_404(AppointmentSlip, id=slip_id)
#     print("found slip =", slip.passport_no, slip.status)

#     if slip.status == "CANCELLED":
#         return JsonResponse(
#             {"message": f"Slip {slip.passport_no} already cancelled."},
#             status=400
#         )

#     slip.status = "CANCELLED"
#     slip.save()
#     print("slip cancelled")

#     mybill = Mybill.objects.filter(sliplist=slip).first()
#     print("bill found =", mybill.id if mybill else None)

#     refunded_amount = 0

#     if mybill and mybill.status != "CANCELLED":
#         mybill.status = "CANCELLED"
#         mybill.save()
#         refunded_amount = mybill.total_amount

#         user = slip.referance_by
#         if user:
#             user.balance += mybill.total_amount
#             user.save()
#             print("user balance updated =", user.username, user.balance)

#     return JsonResponse({
#         "message": f"Slip {slip.passport_no} cancelled successfully.",
#         "refunded_amount": str(refunded_amount),
#     })


from decimal import Decimal
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db import transaction

@login_required(login_url="login")
@require_POST
def cancel_slip(request, slip_id):
    try:
        with transaction.atomic():
            slip = AppointmentSlip.objects.select_for_update().get(id=slip_id)

            if slip.status == "CANCELLED":
                return JsonResponse(
                    {"message": f"Slip {slip.passport_no} already cancelled."},
                    status=400
                )

            slip.status = "CANCELLED"
            slip.save(update_fields=["status"])

            mybill = Mybill.objects.select_for_update().filter(sliplist=slip).first()

            refunded_amount = Decimal("0.00")

            if mybill and mybill.status != "CANCELLED":
                refunded_amount = Decimal(mybill.total_amount or 0)
                mybill.status = "CANCELLED"
                mybill.save()   # refund handled here automatically

            return JsonResponse({
                "message": f"Slip {slip.passport_no} cancelled successfully.",
                "refunded_amount": str(refunded_amount),
            })

    except AppointmentSlip.DoesNotExist:
        return JsonResponse({"message": "Slip not found."}, status=404)

    except Exception as e:
        return JsonResponse({"message": f"Something went wrong: {str(e)}"}, status=500)









#pay view:
import threading
import asyncio
from django.utils import timezone
from .models import AppointmentSlip, BankCard

def run_automation_task(slip_id, card_id):
    """Helper to run the async playwright script in a separate thread"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(wafid_automation_logic(slip_id, card_id))
    loop.close()

@login_required(login_url="login")
def process_payment_view(request, slip_id):
    # 1. Get the Appointment Data
    slip = get_object_or_404(AppointmentSlip, id=slip_id)
    
    # 2. Get the Default Bank Card for this user
    card = BankCard.objects.filter(user=request.user, is_default=True).first()
    
    if not card:
        messages.error(request, "Please add a default Bank Card before paying.")
        return redirect('bill') # or wherever your card management is

    # 3. Update status to Processing
    slip.status = "PROCESSING"
    slip.save()

    # 4. Start the Playwright script in the background
    thread = threading.Thread(target=run_automation_task, args=(slip.id, card.id))
    thread.start()

    messages.info(request, f"Automation started for {slip.passport_no}. Please check status in a moment.")
    return redirect('pending_slip')

async def wafid_automation_logic(slip_id, card_id):
    from playwright.async_api import async_playwright
    
    # Fetch fresh data from DB inside the async task
    try:
        slip = AppointmentSlip.objects.get(id=slip_id)
        card = BankCard.objects.get(id=card_id)
    except Exception as e:
        print(f"Error fetching data: {e}")
        return

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(user_agent="Mozilla...")
        page = await context.new_page()

        try:
            await page.goto("https://wafid.com/en/book-appointment/")

            # Wait for Captcha (This requires your manual/auto solver logic as per your snippet)
            await page.wait_for_function('() => document.querySelector("input[name=\'captcha\']").value.length > 20', timeout=60000)
            
            captcha_token = await page.locator("input[name='captcha']").input_value()
            csrf_token = await page.locator("input[name='csrfmiddlewaretoken']").input_value()

            # Mapping your Model Data to the Payload
            payload = {
                "csrfmiddlewaretoken": csrf_token,
                "country": slip.country.code,
                "city": slip.city.wafid_id,
                "traveled_country": slip.traveled_country,
                "appointment_type": "standard",
                "first_name": slip.first_name,
                "last_name": slip.last_name,
                "dob": slip.dob.strftime("%d/%m/%Y"),
                "nationality": slip.nationality.wafid_id,
                "gender": slip.gender,
                "marital_status": slip.marital_status,
                "passport": slip.passport_no,
                "confirm_passport": slip.passport_no,
                "passport_issue_date": slip.passport_issue_date.strftime("%d/%m/%Y"),
                "passport_issue_place": slip.passport_issue_place,
                "passport_expiry_on": slip.passport_expiry_date.strftime("%d/%m/%Y"),
                "visa_type": slip.visa_type,
                "email": slip.email,
                "phone": slip.phone,
                "national_id": slip.national_id,
                "applied_position": slip.applied_position.wafid_id if slip.applied_position else "",
                "captcha": captcha_token,
                "confirm": "on",
            }

            # Submit Form
            response = await context.request.post("https://wafid.com/en/book-appointment/", form=payload)
            await page.goto(response.url)
            await page.wait_for_load_state("networkidle")

            # Fill Card Details from BankCard Model
            if await page.locator("#pay-form").is_visible():
                await page.fill("#id_card_holder_name", card.card_holder_name)
                await page.fill("#id_card_number", card.card_number)
                await page.fill("#id_expiry_date", card.expiry_date) # Ensure format is MM/YY
                await page.fill("#id_card_security_code", card.cvv)

                async with page.expect_navigation():
                    await page.click("button[type='submit']")

                if "appointment" in page.url and "pay" not in page.url:
                    slip.status = "DONE"
                else:
                    slip.status = "ERROR"
            else:
                slip.status = "ERROR"

        except Exception as e:
            print(f"Automation Error: {e}")
            slip.status = "ERROR"
        
        slip.save()
        await browser.close()

from .tasks import run_wafid_automation



@login_required(login_url="login")
def process_payment_view(request, slip_id):
    # Fetch the slip
    slip = get_object_or_404(AppointmentSlip, id=slip_id)
    
    # Get user's default card
    card = BankCard.objects.filter(user=request.user, is_default=True).first()
    
    if not card:
        messages.error(request, "Error: No default bank card found. Please add one in Bill section.")
        return redirect('bill')

    # Update status to Processing so user sees it
    slip.status = "PROCESSING"
    slip.save()

    # Hand off to Celery
    run_wafid_automation.delay(slip.id, card.id)

    messages.success(request, f"Task started for {slip.passport_no}. Monitor progress in Pending list.")
    return redirect('pending_slip')







