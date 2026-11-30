from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard_home, name="dashboard_home"),
    path("customer/", views.customer_dashboard, name="customer_dashboard"),
    path("admin-panel/", views.admin_dashboard, name="admin_dashboard"),
]






                     