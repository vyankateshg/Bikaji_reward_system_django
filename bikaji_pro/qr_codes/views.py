from django.shortcuts import render

# Create your views here.
from io import BytesIO
from django.contrib import messages
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
import qrcode

from products.models import ProductBatch, ProductUnit
from wallet.models import PointsTransaction
from .models import QRCode


def _is_admin(user):
    if not user or not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    role = getattr(user, "role", "")
    return isinstance(role, str) and role.strip().lower() in {"admin", "administrator"}


def batch_qr_codes(request, batch_id):
    """
    Admin view to generate and view QR codes for every unit in a batch.
    """
    if not request.user.is_authenticated:
        messages.error(request, "Please log in to continue.")
        return redirect("login_page")

    if not _is_admin(request.user):
        messages.error(request, "Only administrators can generate or view batch QR codes.")
        return redirect("product_list")

    batch = get_object_or_404(
        ProductBatch.objects.select_related("product", "product__category"),
        id=batch_id,
    )

    units = list(
        ProductUnit.objects.select_related("batch", "batch__product")
        .filter(batch=batch)
        .order_by("unit_number")
    )

    # Ensure every unit in the batch has a QRCode record
    existing_map = {
        qr.unit_id: qr
        for qr in QRCode.objects.select_related("unit").filter(unit__in=units)
    }
    missing_qrs = [QRCode(unit=u) for u in units if u.id not in existing_map]
    if missing_qrs:
        QRCode.objects.bulk_create(missing_qrs)

    qr_items = []
    for qr in QRCode.objects.select_related(
        "unit", "unit__batch", "unit__batch__product", "redeemed_by"
    ).filter(unit__in=units).order_by("unit__unit_number"):
        claim_path = reverse("claim_qr_token", kwargs={"token": qr.token})
        claim_url = request.build_absolute_uri(claim_path)
        qr_items.append(
            {
                "qr": qr,
                "claim_url": claim_url,
            }
        )

    context = {
        "batch": batch,
        "product": batch.product,
        "qr_items": qr_items,
    }
    return render(request, "qr_codes/batch_qr_list.html", context)


def qr_image_png(request, token):
    """
    Renders a PNG QR image encoding the claim URL for the given token.
    """
    qr_obj = get_object_or_404(
        QRCode.objects.select_related("unit", "unit__batch", "unit__batch__product"),
        token=token,
    )
    claim_url = request.build_absolute_uri(
        reverse("claim_qr_token", kwargs={"token": qr_obj.token})
    )

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=3,
    )
    qr.add_data(claim_url)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)

    return HttpResponse(buffer.getvalue(), content_type="image/png")


# def claim_qr(request, token=None):
#     """
#     Customer QR claim page:
#     - If unauthenticated and a token is scanned, saves token in session and
#       redirects to register_page so they can register/log in first.
#     - On POST, atomically marks QR + unit redeemed and credits wallet points.
#     """
#     submitted_token = (token or request.POST.get("token", "") or request.GET.get("token", "")).strip()

#     if submitted_token and not request.user.is_authenticated:
#         request.session["pending_qr_token"] = submitted_token
#         messages.info(
#             request,
#             "Please register or log in first so we can credit your QR reward points to your wallet.",
#         )
#         return redirect("register_page")

#     # If user just registered/logged in and has a pending token in session
#     if not submitted_token and request.user.is_authenticated and request.session.get("pending_qr_token"):
#         submitted_token = request.session.get("pending_qr_token", "").strip()

#     if not request.user.is_authenticated:
#         messages.error(request, "Please log in to claim QR reward points.")
#         return redirect("login_page")

#     qr_obj = None
#     error_message = None

#     if submitted_token:
#         qr_obj = (
#             QRCode.objects.select_related(
#                 "unit",
#                 "unit__batch",
#                 "unit__batch__product",
#                 "unit__batch__product__category",
#             )
#             .filter(token=submitted_token)
#             .first()
#         )
#         if not qr_obj:
#             error_message = "Invalid or unrecognized QR code."
#         elif qr_obj.is_redeemed or qr_obj.unit.status != ProductUnit.Status.AVAILABLE:
#             error_message = "This QR code has already been redeemed or is no longer available."
#         elif not qr_obj.unit.batch.product.is_eligible:
#             error_message = "This product is not eligible for reward points."

#     if request.method == "POST":
#         if not submitted_token:
#             messages.error(request, "Please enter or scan a valid QR token.")
#             return redirect("claim_qr")

#         with transaction.atomic():
#             locked_qr = (
#                 QRCode.objects.select_for_update()
#                 .select_related(
#                     "unit",
#                     "unit__batch",
#                     "unit__batch__product",
#                 )
#                 .filter(token=submitted_token)
#                 .first()
#             )

#             if not locked_qr:
#                 messages.error(request, "Invalid QR code.")
#                 return redirect("claim_qr")

#             locked_unit = ProductUnit.objects.select_for_update().get(id=locked_qr.unit_id)
#             product = locked_unit.batch.product

#             if locked_qr.is_redeemed or locked_unit.status != ProductUnit.Status.AVAILABLE:
#                 messages.error(request, "This QR code has already been claimed.")
#                 return redirect("claim_qr_token", token=locked_qr.token)

#             if not product.is_eligible or product.reward_points < 1:
#                 messages.error(request, "This product is not eligible for points.")
#                 return redirect("claim_qr_token", token=locked_qr.token)

#             locked_qr.is_redeemed = True
#             locked_qr.redeemed_by = request.user
#             locked_qr.redeemed_at = timezone.now()
#             locked_qr.save(update_fields=["is_redeemed", "redeemed_by", "redeemed_at"])

#             locked_unit.status = ProductUnit.Status.REDEEMED
#             locked_unit.save(update_fields=["status"])

#             PointsTransaction.credit_qr_points(
#                 user=request.user,
#                 points=product.reward_points,
#                 unit_code=locked_unit.unit_code,
#                 note=f"Claimed {product.name} (Batch {locked_unit.batch.batch_number})",
#             )

#             request.session.pop("pending_qr_token", None)

#         messages.success(
#             request,
#             f"Congratulations! {product.reward_points} points have been added to your wallet.",
#         )
#         return redirect("wallet_home")

#     context = {
#         "token": submitted_token,
#         "qr_obj": qr_obj,
#         "error_message": error_message,
#         "is_admin": _is_admin(request.user),
#     }
#     return render(request, "qr_codes/claim_qr.html", context)

from django.contrib import messages
from django.db import transaction
from django.shortcuts import redirect, render
from django.utils import timezone

from products.models import ProductUnit
from wallet.models import PointsTransaction
from .models import QRCode


def claim_qr(request, token=None):
    submitted_value = (
        token
        or request.POST.get("code")
        or request.POST.get("token")
        or request.GET.get("code")
        or request.GET.get("token")
        or ""
    ).strip()

    if submitted_value and not request.user.is_authenticated:
        request.session["pending_qr_token"] = submitted_value
        messages.info(
            request,
            "Please register or log in first so we can credit your QR reward points to your wallet.",
        )
        return redirect("register_page")

    if not submitted_value and request.user.is_authenticated and request.session.get("pending_qr_token"):
        submitted_value = str(request.session.get("pending_qr_token", "")).strip()

    if not request.user.is_authenticated:
        messages.error(request, "Please log in to claim QR reward points.")
        return redirect("login_page")

    def _find_unit_and_qr(raw_val):
        # 1. Try matching QRCode.token first
        qr_match = (
            QRCode.objects.select_related(
                "unit",
                "unit__batch",
                "unit__batch__product",
                "unit__batch__product__category",
            )
            .filter(token=raw_val)
            .first()
        )
        if qr_match:
            return qr_match.unit, qr_match

        # 2. Otherwise try matching ProductUnit.unit_code (case-insensitive)
        unit_match = (
            ProductUnit.objects.select_related(
                "batch",
                "batch__product",
                "batch__product__category",
            )
            .filter(unit_code__iexact=raw_val)
            .first()
        )
        if unit_match:
            qr_for_unit, _ = QRCode.objects.get_or_create(unit=unit_match)
            return unit_match, qr_for_unit

        return None, None

    if request.method == "POST":
        if not submitted_value:
            messages.error(request, "Please enter or scan a valid QR token or unit code.")
            return redirect("claim_qr")

        with transaction.atomic():
            unit_obj, qr_obj = _find_unit_and_qr(submitted_value)
            if not unit_obj or not qr_obj:
                messages.error(
                    request,
                    f'No matching QR code or unit found for "{submitted_value}".',
                )
                return redirect("claim_qr")

            locked_qr = QRCode.objects.select_for_update().get(id=qr_obj.id)
            locked_unit = (
                ProductUnit.objects.select_for_update()
                .select_related("batch", "batch__product")
                .get(id=unit_obj.id)
            )
            product = locked_unit.batch.product

            if locked_qr.is_redeemed or locked_unit.status != ProductUnit.Status.AVAILABLE:
                messages.error(request, "This QR code has already been claimed.")
                return redirect("claim_qr")

            if not product.is_eligible or product.reward_points < 1:
                messages.error(request, "This product is not eligible for points.")
                return redirect("claim_qr")

            locked_qr.is_redeemed = True
            locked_qr.redeemed_by = request.user
            locked_qr.redeemed_at = timezone.now()
            locked_qr.save(update_fields=["is_redeemed", "redeemed_by", "redeemed_at"])

            locked_unit.status = ProductUnit.Status.REDEEMED
            locked_unit.save(update_fields=["status"])

            PointsTransaction.credit_qr_points(
                user=request.user,
                points=product.reward_points,
                unit_code=locked_unit.unit_code,
                note=f"Claimed {product.name} (Batch {locked_unit.batch.batch_number})",
            )

            request.session.pop("pending_qr_token", None)

        messages.success(
            request,
            f"Congratulations! {product.reward_points} points have been added to your wallet.",
        )
        return redirect("wallet_home")

    context = {
        "token": submitted_value,
        "is_admin": request.user.is_superuser
        or str(getattr(request.user, "role", "")).strip().lower() in {"admin", "administrator"},
    }
    return render(request, "qr_codes/claim_qr.html", context)

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas


def batch_qr_pdf(request, batch_id):
    """
    Admin view that exports a printable A4 PDF containing up to 34 QR codes per page
    for all units in the selected batch.
    """
    if not request.user.is_authenticated:
        messages.error(request, "Please log in to continue.")
        return redirect("login_page")

    if not _is_admin(request.user):
        messages.error(request, "Only administrators can download batch QR PDFs.")
        return redirect("product_list")

    batch = get_object_or_404(
        ProductBatch.objects.select_related("product", "product__category"),
        id=batch_id,
    )

    units = list(
        ProductUnit.objects.select_related("batch", "batch__product")
        .filter(batch=batch)
        .order_by("unit_number")
    )

    existing_map = {
        qr.unit_id: qr
        for qr in QRCode.objects.select_related("unit").filter(unit__in=units)
    }
    missing_qrs = [QRCode(unit=u) for u in units if u.id not in existing_map]
    if missing_qrs:
        QRCode.objects.bulk_create(missing_qrs)

    qr_records = list(
        QRCode.objects.select_related("unit", "unit__batch", "unit__batch__product")
        .filter(unit__in=units)
        .order_by("unit__unit_number")
    )

    pdf_buffer = BytesIO()
    page_width, page_height = A4  # 210mm x 297mm

    margin_x = 10 * mm
    top_margin = 18 * mm
    bottom_margin = 12 * mm

    cols = 5
    rows = 7
    per_page = 34  # Strictly 34 QR codes per page (5x7 grid = 35 slots, 34 used)

    usable_width = page_width - (2 * margin_x)
    usable_height = page_height - top_margin - bottom_margin

    gap_x = 2.5 * mm
    gap_y = 2.5 * mm

    cell_w = (usable_width - (cols - 1) * gap_x) / cols
    cell_h = (usable_height - (rows - 1) * gap_y) / rows

    c = canvas.Canvas(pdf_buffer, pagesize=A4)
    c.setTitle(f"Bikaji_QR_Batch_{batch.batch_number}")

    total_pages = max(1, (len(qr_records) + per_page - 1) // per_page)

    for page_idx in range(total_pages):
        start = page_idx * per_page
        end = start + per_page
        page_items = qr_records[start:end]

        # Header
        c.setFillColor(colors.HexColor("#9F191F"))
        c.setFont("Helvetica-Bold", 11)
        c.drawString(
            margin_x,
            page_height - 11 * mm,
            f"Bikaji Rewards — {batch.product.name} | Batch: {batch.batch_number}",
        )
        c.setFillColor(colors.HexColor("#5C534A"))
        c.setFont("Helvetica", 8)
        c.drawRightString(
            page_width - margin_x,
            page_height - 11 * mm,
            f"Page {page_idx + 1} of {total_pages} ({len(page_items)} QRs)",
        )

        for idx, qr_obj in enumerate(page_items):
            r = idx // cols
            col = idx % cols

            # Top-to-bottom row placement
            x = margin_x + col * (cell_w + gap_x)
            y = page_height - top_margin - (r + 1) * cell_h - r * gap_y

            # Cell border
            c.setStrokeColor(colors.HexColor("#EADFD2"))
            c.setLineWidth(0.6)
            c.setFillColor(colors.white)
            c.rect(x, y, cell_w, cell_h, stroke=1, fill=1)

            # Build claim URL & QR image
            claim_url = request.build_absolute_uri(
                reverse("claim_qr_token", kwargs={"token": qr_obj.token})
            )
            qr_gen = qrcode.QRCode(
                version=None,
                error_correction=qrcode.constants.ERROR_CORRECT_M,
                box_size=6,
                border=2,
            )
            qr_gen.add_data(claim_url)
            qr_gen.make(fit=True)
            pil_img = qr_gen.make_image(fill_color="black", back_color="white")

            img_buf = BytesIO()
            pil_img.save(img_buf, format="PNG")
            img_buf.seek(0)

            qr_size = min(cell_w - 6 * mm, cell_h - 9 * mm)
            qr_x = x + (cell_w - qr_size) / 2
            qr_y = y + cell_h - qr_size - 2 * mm

            c.drawImage(
                ImageReader(img_buf),
                qr_x,
                qr_y,
                width=qr_size,
                height=qr_size,
                preserveAspectRatio=True,
            )

            # Unit label below QR
            c.setFillColor(colors.HexColor("#1E1B18"))
            c.setFont("Helvetica-Bold", 6.5)
            c.drawCentredString(
                x + cell_w / 2,
                y + 4.2 * mm,
                f"#{qr_obj.unit.unit_number} • {qr_obj.unit.unit_code}",
            )
            c.setFillColor(colors.HexColor("#9F191F"))
            c.setFont("Helvetica", 6)
            c.drawCentredString(
                x + cell_w / 2,
                y + 1.4 * mm,
                f"{batch.product.reward_points} pts",
            )

        if page_idx < total_pages - 1:
            c.showPage()

    c.save()
    pdf_buffer.seek(0)

    response = HttpResponse(pdf_buffer.getvalue(), content_type="application/pdf")
    response["Content-Disposition"] = (
        f'attachment; filename="bikaji_qr_batch_{batch.batch_number}_34per_page.pdf"'
    )
    return response