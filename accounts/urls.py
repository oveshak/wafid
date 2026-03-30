from django.urls import path
from . import views

urlpatterns = [
    path("", views.root_view, name="root"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("register/", views.register_view, name="register"),
    path("home/", views.home_view, name="home"),
    path("error/", views.error_view, name="error"),
    path("done/", views.done_view, name="done"),
    path("pending/", views.pending_view, name="pending_slip"),
    path("create/", views.create_view, name="create"),
    path("bill/", views.bill_view, name="bill"),
    path("singlebill/<int:bill_id>/", views.singlebill_view, name="singlebill"),
    
    # path("city/", views.city_view, name="city"),
    # path("singlecity/", views.singlecity_view, name="singlecity"),
    path("city/", views.city_view, name="city"),
    path("city/<int:city_id>/", views.singlecity_view, name="singlecity"),


    path("transection/", views.transection_view, name="transection"),
    path("singletransection/<int:user_id>/", views.single_transection_view, name="singletransection"),



    path("need-center/", views.need_center_view, name="need-center"),
    path("singlecity/", views.singlecity_view, name="singlecity"),
    # ADD THIS LINE:
    path('ajax/load-cities/', views.load_cities, name='ajax_load_cities'),
    path("ajax/load-centers/", views.load_centers, name="ajax_load_centers"),

    
    path("pay-now/<int:slip_id>/", views.process_payment_view, name="pay_now"),
   
    path('cancel-slip/<int:slip_id>/', views.cancel_slip, name='cancel_slip'),


]
