from django.db import models

# Create your models here.
import secrets
from django.conf import settings
from django.db import models
from products.models import ProductUnit


def _generate_unique_token():
    while True:
        token = secrets.token_urlsafe(16)
        if not QRCode.objects.filter(token=token).exists():
            return token


class QRCode(models.Model):
    unit = models.OneToOneField(
        ProductUnit,
        on_delete=models.CASCADE,
        related_name="qr_code",
    )
    token = models.CharField(max_length=64, unique=True, default=_generate_unique_token)
    is_redeemed = models.BooleanField(default=False)
    redeemed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="redeemed_qr_codes",
    )
    redeemed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["unit__unit_number"]

    def __str__(self):
        return f"QR for {self.unit.unit_code} ({'Redeemed' if self.is_redeemed else 'Active'})"

    @classmethod
    def get_or_create_for_unit(cls, unit):
        qr_obj, _ = cls.objects.get_or_create(unit=unit)
        return qr_obj