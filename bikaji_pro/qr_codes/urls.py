from django.urls import path
from . import views

urlpatterns = [
    path("batch/<int:batch_id>/", views.batch_qr_codes, name="batch_qr_codes"),
    path("batch/<int:batch_id>/pdf/", views.batch_qr_pdf, name="batch_qr_pdf"),
    path("image/<str:token>.png", views.qr_image_png, name="qr_image_png"),
    path("claim/", views.claim_qr, name="claim_qr"),
    path("claim/<str:token>/", views.claim_qr, name="claim_qr_token"),
]