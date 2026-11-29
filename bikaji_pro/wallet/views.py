from django.shortcuts import render

# Create your views here.
from django.contrib import messages
from django.db.models import Sum
from django.shortcuts import redirect, render

from .models import PointsTransaction


def wallet_home(request):
    if not request.user.is_authenticated:
        messages.error(request, "Please log in to view your wallet.")
        return redirect("login_page")

    transactions = PointsTransaction.objects.select_related("user").filter(
        user=request.user
    )

    balance = PointsTransaction.get_balance_for_user(request.user)
    total_earned = (
        transactions.filter(points__gt=0).aggregate(total=Sum("points"))["total"] or 0
    )
    spent_raw = (
        transactions.filter(points__lt=0).aggregate(total=Sum("points"))["total"] or 0
    )
    total_spent = abs(spent_raw)

    context = {
        "balance": balance,
        "total_earned": total_earned,
        "total_spent": total_spent,
        "transactions": transactions,
    }
    return render(request, "wallet/wallet_home.html", context)
