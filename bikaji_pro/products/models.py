from django.db import models

# Create your models here.
from decimal import Decimal
import secrets
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models, transaction


class ProductCategory(models.Model):
    name = models.CharField(max_length=120, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Product categories"

    def __str__(self):
        return self.name


class Product(models.Model):
    class PackingType(models.TextChoices):
        BOX = "BOX", "Box"
        PACKET = "PACKET", "Packet"

    category = models.ForeignKey(
        ProductCategory,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="products",
    )
    name = models.CharField(max_length=150)
    sku = models.CharField(max_length=60, unique=True)
    description = models.TextField(blank=True)
    packing = models.CharField(
        max_length=20,
        choices=PackingType.choices,
        default=PackingType.BOX,
    )
    mrp = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("150.01"))],
    )
    reward_points = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def clean(self):
        super().clean()
        if self.packing not in {self.PackingType.BOX, self.PackingType.PACKET}:
            raise ValidationError(
                {"packing": "Only products with Box or Packet packing are eligible."}
            )
        if self.mrp is None or self.mrp <= Decimal("150.00"):
            raise ValidationError(
                {"mrp": "Product MRP must be strictly greater than ₹150."}
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def is_eligible(self):
        return (
            self.is_active
            and self.packing in {self.PackingType.BOX, self.PackingType.PACKET}
            and self.mrp is not None
            and self.mrp > Decimal("150.00")
            and self.reward_points > 0
        )

    def __str__(self):
        return f"{self.name} ({self.get_packing_display()} - ₹{self.mrp})"

class ProductBatch(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="batches",
    )
    batch_number = models.CharField(max_length=80)
    unit_count = models.PositiveIntegerField(
        default=100,
        validators=[MinValueValidator(1)],
    )
    manufactured_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["product", "batch_number"],
                name="unique_batch_number_per_product",
            )
        ]

    def __str__(self):
        return f"{self.product.name} - Batch {self.batch_number} ({self.unit_count} units)"

    @classmethod
    def generate_batch_number(cls, product):
        existing_numbers = set(
            cls.objects.filter(product=product).values_list("batch_number", flat=True)
        )
        next_index = cls.objects.filter(product=product).count() + 1
        sku_part = product.sku[:8].upper()

        while True:
            candidate = f"BATCH-{sku_part}-{next_index:03d}"
            if candidate not in existing_numbers:
                return candidate
            next_index += 1

    @classmethod
    def create_with_units(
        cls, product, batch_number=None, unit_count=100, manufactured_date=None
    ):
        """
        Creates a ProductBatch (auto-generating batch_number if omitted) and
        generates `unit_count` (default 100) unique ProductUnit records.
        """
        resolved_batch_number = (
            batch_number.strip().upper()
            if batch_number and batch_number.strip()
            else cls.generate_batch_number(product)
        )

        with transaction.atomic():
            batch = cls.objects.create(
                product=product,
                batch_number=resolved_batch_number,
                unit_count=unit_count,
                manufactured_date=manufactured_date,
            )

            existing_codes = set(
                ProductUnit.objects.values_list("unit_code", flat=True)
            )
            generated_codes = set()
            units_to_create = []

            prefix = f"BKJ-{product.sku[:8].upper()}-"

            while len(units_to_create) < unit_count:
                token = secrets.token_hex(4).upper()
                code = f"{prefix}{token}"
                if code not in existing_codes and code not in generated_codes:
                    generated_codes.add(code)
                    units_to_create.append(
                        ProductUnit(
                            batch=batch,
                            unit_number=len(units_to_create) + 1,
                            unit_code=code,
                        )
                    )

            ProductUnit.objects.bulk_create(units_to_create)
            return batch
        
class ProductUnit(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "AVAILABLE", "Available"
        REDEEMED = "REDEEMED", "Redeemed"
        DISABLED = "DISABLED", "Disabled"

    batch = models.ForeignKey(
        ProductBatch,
        on_delete=models.CASCADE,
        related_name="units",
    )
    unit_number = models.PositiveIntegerField()
    unit_code = models.CharField(max_length=40, unique=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.AVAILABLE,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["unit_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["batch", "unit_number"],
                name="unique_unit_number_per_batch",
            )
        ]

    def __str__(self):
        return f"{self.unit_code} (Batch {self.batch.batch_number})"