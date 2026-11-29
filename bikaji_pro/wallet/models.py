from django.db import models

# Create your models here.
from django.conf import settings
from django.db import models
from django.db.models import Sum


class PointsTransaction(models.Model):
    class TransactionType(models.TextChoices):
        EARN = "EARN", "Earned"
        SPEND = "SPEND", "Spent"
        ADJUSTMENT = "ADJUSTMENT", "Adjustment"

    class SourceType(models.TextChoices):
        QR_CLAIM = "QR_CLAIM", "QR Claim"
        REWARD_CLAIM = "REWARD_CLAIM", "Reward Claim"
        ADMIN_ADJUSTMENT = "ADMIN_ADJUSTMENT", "Admin Adjustment"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="points_transactions",
    )
    transaction_type = models.CharField(
        max_length=20,
        choices=TransactionType.choices,
        default=TransactionType.EARN,
    )
    source = models.CharField(
        max_length=25,
        choices=SourceType.choices,
        default=SourceType.QR_CLAIM,
    )
    # Positive for points added (EARN / positive ADJUSTMENT),
    # negative for points deducted (SPEND / negative ADJUSTMENT).
    points = models.IntegerField()
    reference_code = models.CharField(max_length=100, blank=True)
    note = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        sign = "+" if self.points > 0 else ""
        return f"{self.user} | {sign}{self.points} pts ({self.get_source_display()})"

    @classmethod
    def get_balance_for_user(cls, user):
        if not user or not user.is_authenticated:
            return 0
        total = cls.objects.filter(user=user).aggregate(total=Sum("points"))["total"]
        return total or 0

    @classmethod
    def credit_qr_points(cls, user, points, unit_code="", note=""):
        if points <= 0:
            raise ValueError("Points to credit must be greater than 0.")

        return cls.objects.create(
            user=user,
            transaction_type=cls.TransactionType.EARN,
            source=cls.SourceType.QR_CLAIM,
            points=points,
            reference_code=unit_code,
            note=note or f"Points earned from unit {unit_code}".strip(),
        )