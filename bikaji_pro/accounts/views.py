from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout

from .models import User


# =========================
# CUSTOMER REGISTRATION
# =========================

def register_page(request):

    if request.method == "POST":

        phone = request.POST.get("phone", "").strip()
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if not phone or not password:
            messages.error(request, "Phone number and password are required.")
            return redirect("register_page")

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect("register_page")

        if User.objects.filter(phone=phone).exists():
            messages.error(request, "This phone number is already registered.")
            return redirect("register_page")

        user = User.objects.create_user(
            phone=phone,
            password=password,
            first_name=first_name,
            last_name=last_name,
            role="Customer"
        )

        messages.success(request, "Registration successful! Please login.")
        return redirect("login_page")

    return render(request, "accounts/register.html")


# =========================
# CUSTOMER LOGIN
# =========================

def login_page(request):

    if request.method == "POST":

        phone = request.POST.get("phone", "").strip()
        password = request.POST.get("password")

        user = authenticate(
            request,
            phone=phone,
            password=password
        )

        if user is not None:

            auth_login(request, user)

            messages.success(
                request,
                "Welcome back! You have logged in successfully."
            )

            # Redirect to the home/dashboard page
            return redirect("update_profile")

        else:

            messages.error(request, "Invalid phone number or password.")
            return redirect("login_page")

    return render(request, "accounts/login.html")


# =========================
# CUSTOMER LOGOUT
# =========================

def logout_page(request):

    if request.method == "POST":

        auth_logout(request)

        messages.success(
            request,
            "You have been successfully logged out."
        )

    return redirect("login_page")


# =========================
# UPDATE CUSTOMER PROFILE
# =========================

def update_profile(request):

    if not request.user.is_authenticated:
        messages.error(request, "Please login to update your profile.")
        return redirect("login_page")

    if request.method == "POST":

        phone = request.POST.get("phone", "").strip()
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()

        if not phone:
            messages.error(request, "Phone number is required.")
            return redirect("update_profile")

        # Check whether another user already has this phone number
        if User.objects.filter(phone=phone).exclude(
            id=request.user.id
        ).exists():

            messages.error(
                request,
                "This phone number is already registered."
            )

            return redirect("update_profile")

        user = request.user

        user.phone = phone
        user.first_name = first_name
        user.last_name = last_name

        user.save()

        messages.success(request, "Profile updated successfully!")

        return redirect("update_profile")

    return render(request, "accounts/update_profile.html")