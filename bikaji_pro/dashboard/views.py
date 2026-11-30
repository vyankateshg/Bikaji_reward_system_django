from django.shortcuts import render

from django.contrib import messages
from django.db.models import Count, Q
from django.shortcuts import redirect, render

from products.models import Product, ProductBatch, ProductUnit
from wallet.models import PointsTransaction


def _is_admin(user):
    if not user or not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    role = getattr(user, "role", "")
    return isinstance(role, str) and role.strip().lower() in {"admin", "administrator"}


def dashboard_home(request):
    """
    Entry point that sends authenticated users to their role-specific dashboard,
    or redirects guests to login_page.
    """
    if not request.user.is_authenticated:
        messages.info(request, "Please log in to access your dashboard.")
        return redirect("login_page")

    if _is_admin(request.user):
        return redirect("admin_dashboard")
    return redirect("customer_dashboard")


def customer_dashboard(request):
    if not request.user.is_authenticated:
        messages.error(request, "Please log in to view your dashboard.")
        return redirect("login_page")

    if _is_admin(request.user):
        return redirect("admin_dashboard")

    balance = PointsTransaction.get_balance_for_user(request.user)
    recent_transactions = (
        PointsTransaction.objects.select_related("user")
        .filter(user=request.user)[:5]
    )

    context = {
        "balance": balance,
        "recent_transactions": recent_transactions,
    }
    return render(request, "dashboard/customer_dashboard.html", context)


def admin_dashboard(request):
    if not request.user.is_authenticated:
        messages.error(request, "Please log in to continue.")
        return redirect("login_page")

    if not _is_admin(request.user):
        messages.error(request, "Only administrators can access the admin dashboard.")
        return redirect("customer_dashboard")

    unit_stats = ProductUnit.objects.aggregate(
        total_units=Count("id"),
        redeemed_units=Count("id", filter=Q(status=ProductUnit.Status.REDEEMED)),
    )

    context = {
        "total_products": Product.objects.count(),
        "total_batches": ProductBatch.objects.count(),
        "total_units": unit_stats["total_units"] or 0,
        "redeemed_units": unit_stats["redeemed_units"] or 0,
    }
    return render(request, "dashboard/admin_dashboard.html", context)