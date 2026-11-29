from django.shortcuts import render

# Create your views here.
from datetime import date
from decimal import Decimal, InvalidOperation
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.db.models import Count, Prefetch
from django.shortcuts import get_object_or_404, redirect, render

from .models import Product, ProductBatch, ProductCategory, ProductUnit


def _is_admin(user):
    if not user or not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    role = getattr(user, "role", "")
    return isinstance(role, str) and role.strip().lower() in {"admin", "administrator"}


def product_list(request):
    """
    Lists products using select_related('category') and prefetch_related('batches').
    - Admins see all products, batch counts, and a button/link to create a batch.
    - Customers see active eligible products (Box or Packet, MRP > 150).
    """
    is_admin = _is_admin(request.user)
    categories = ProductCategory.objects.filter(is_active=True)
    selected_category = request.GET.get("category", "").strip()
    selected_packing = request.GET.get("packing", "").strip().upper()

    batches_qs = ProductBatch.objects.select_related("product").annotate(
        total_units=Count("units")
    )

    products_qs = (
        Product.objects.select_related("category")
        .prefetch_related(Prefetch("batches", queryset=batches_qs))
        .annotate(batch_count=Count("batches", distinct=True))
    )

    if not is_admin:
        products_qs = products_qs.filter(
            is_active=True,
            packing__in=[Product.PackingType.BOX, Product.PackingType.PACKET],
            mrp__gt=Decimal("150.00"),
            reward_points__gt=0,
        )

    if selected_category.isdigit():
        products_qs = products_qs.filter(category_id=int(selected_category))

    if selected_packing in {Product.PackingType.BOX, Product.PackingType.PACKET}:
        products_qs = products_qs.filter(packing=selected_packing)

    context = {
        "products": products_qs,
        "categories": categories,
        "selected_category": selected_category,
        "selected_packing": selected_packing,
        "is_admin": is_admin,
    }
    return render(request, "products/product_list.html", context)


def add_product(request):
    """
    Admin-only view to add a product via plain HTML POST.
    Enforces Box or Packet packing and MRP strictly > 150.
    """
    if not request.user.is_authenticated:
        messages.error(request, "Please log in to continue.")
        return redirect("login_page")

    if not _is_admin(request.user):
        messages.error(request, "Only administrators can add products.")
        return redirect("product_list")

    categories = ProductCategory.objects.filter(is_active=True)

    form_data = {
        "name": "",
        "sku": "",
        "category_id": "",
        "packing": Product.PackingType.BOX,
        "mrp": "",
        "reward_points": "",
        "description": "",
        "is_active": True,
    }

    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        sku = request.POST.get("sku", "").strip().upper()
        category_id = request.POST.get("category", "").strip()
        packing = request.POST.get("packing", "").strip().upper()
        raw_mrp = request.POST.get("mrp", "").strip()
        raw_points = request.POST.get("reward_points", "").strip()
        description = request.POST.get("description", "").strip()
        is_active = request.POST.get("is_active") == "on"

        form_data = {
            "name": name,
            "sku": sku,
            "category_id": category_id,
            "packing": packing or Product.PackingType.BOX,
            "mrp": raw_mrp,
            "reward_points": raw_points,
            "description": description,
            "is_active": is_active,
        }

        errors = []

        if not name:
            errors.append("Product name is required.")
        if not sku:
            errors.append("Product SKU is required.")
        if packing not in {Product.PackingType.BOX, Product.PackingType.PACKET}:
            errors.append("Only Box or Packet packing is allowed.")

        mrp_value = None
        try:
            mrp_value = Decimal(raw_mrp)
            if mrp_value <= Decimal("150.00"):
                errors.append("MRP must be strictly greater than ₹150.")
        except (InvalidOperation, TypeError):
            errors.append("Enter a valid MRP strictly greater than ₹150.")

        points_value = None
        try:
            points_value = int(raw_points)
            if points_value < 1:
                errors.append("Reward points must be at least 1.")
        except (ValueError, TypeError):
            errors.append("Enter a valid whole number for reward points.")

        category_obj = None
        if category_id:
            if category_id.isdigit():
                category_obj = ProductCategory.objects.filter(
                    id=int(category_id), is_active=True
                ).first()
                if not category_obj:
                    errors.append("Selected category does not exist or is inactive.")
            else:
                errors.append("Invalid category selection.")

        if errors:
            for err in errors:
                messages.error(request, err)
            return render(
                request,
                "products/add_product.html",
                {"categories": categories, "form_data": form_data},
            )

        try:
            product = Product(
                category=category_obj,
                name=name,
                sku=sku,
                description=description,
                packing=packing,
                mrp=mrp_value,
                reward_points=points_value,
                is_active=is_active,
            )
            product.save()
            messages.success(
                request,
                f'Product "{product.name}" ({product.get_packing_display()}, ₹{product.mrp}) added.',
            )
            return redirect("product_list")
        except IntegrityError:
            messages.error(request, "A product with this SKU already exists.")
        except ValidationError as exc:
            for field_errors in exc.message_dict.values():
                for err in field_errors:
                    messages.error(request, err)

    return render(
        request,
        "products/add_product.html",
        {"categories": categories, "form_data": form_data},
    )


def create_batch(request, product_id):
    """
    Admin-only view to create a batch for a specific product and generate
    unique unit codes (default 100 units per batch).
    """
    if not request.user.is_authenticated:
        messages.error(request, "Please log in to continue.")
        return redirect("login_page")

    if not _is_admin(request.user):
        messages.error(request, "Only administrators can create batches.")
        return redirect("product_list")

    product = get_object_or_404(
        Product.objects.select_related("category"),
        id=product_id,
    )

    batches = (
        ProductBatch.objects.select_related("product", "product__category")
        .filter(product=product)
        .annotate(generated_units_count=Count("units"))
    )

    form_data = {
        "batch_number": "",
        "unit_count": "100",
        "manufactured_date": "",
    }

    if request.method == "POST":
        batch_number = request.POST.get("batch_number", "").strip().upper()
        raw_unit_count = request.POST.get("unit_count", "100").strip()
        raw_mfg_date = request.POST.get("manufactured_date", "").strip()

        form_data = {
            "batch_number": batch_number,
            "unit_count": raw_unit_count or "100",
            "manufactured_date": raw_mfg_date,
        }

        errors = []

        if not product.is_eligible:
            errors.append(
                "This product is not eligible (must be active, Box/Packet, and MRP > ₹150)."
            )

        if not batch_number:
            errors.append("Batch number is required.")

        unit_count = 100
        try:
            unit_count = int(raw_unit_count)
            if unit_count < 1 or unit_count > 5000:
                errors.append("Number of units must be between 1 and 5000 (default 100).")
        except (ValueError, TypeError):
            errors.append("Enter a valid number of units (default 100).")

        mfg_date = None
        if raw_mfg_date:
            try:
                mfg_date = date.fromisoformat(raw_mfg_date)
            except ValueError:
                errors.append("Enter a valid manufacturing date (YYYY-MM-DD).")

        if errors:
            for err in errors:
                messages.error(request, err)
            return render(
                request,
                "products/create_batch.html",
                {
                    "product": product,
                    "batches": batches,
                    "form_data": form_data,
                },
            )

        try:
            batch = ProductBatch.create_with_units(
                product=product,
                batch_number=batch_number,
                unit_count=unit_count,
                manufactured_date=mfg_date,
            )
            messages.success(
                request,
                f'Batch "{batch.batch_number}" created with {batch.unit_count} unique unit codes for "{product.name}".',
            )
            return redirect("batch_detail", batch_id=batch.id)
        except IntegrityError:
            messages.error(
                request,
                f'Batch number "{batch_number}" already exists for "{product.name}".',
            )

    return render(
        request,
        "products/create_batch.html",
        {
            "product": product,
            "batches": batches,
            "form_data": form_data,
        },
    )


def batch_detail(request, batch_id):
    """
    Shows a batch and its generated unique unit codes with select_related
    for fast category + product + batch access.
    """
    if not request.user.is_authenticated:
        messages.error(request, "Please log in to continue.")
        return redirect("login_page")

    if not _is_admin(request.user):
        messages.error(request, "Only administrators can view batch unit codes.")
        return redirect("product_list")

    batch = get_object_or_404(
        ProductBatch.objects.select_related("product", "product__category"),
        id=batch_id,
    )
    units = ProductUnit.objects.select_related(
        "batch", "batch__product", "batch__product__category"
    ).filter(batch=batch)

    context = {
        "batch": batch,
        "product": batch.product,
        "units": units,
    }
    return render(request, "products/batch_detail.html", context)


def toggle_product_status(request, product_id):
    if not request.user.is_authenticated:
        messages.error(request, "Please log in to continue.")
        return redirect("login_page")

    if not _is_admin(request.user):
        messages.error(request, "Only administrators can update product status.")
        return redirect("product_list")

    if request.method == "POST":
        product = get_object_or_404(Product, id=product_id)
        product.is_active = not product.is_active
        product.save(update_fields=["is_active", "updated_at"])
        state = "activated" if product.is_active else "deactivated"
        messages.success(request, f'"{product.name}" has been {state}.')

    return redirect("product_list")