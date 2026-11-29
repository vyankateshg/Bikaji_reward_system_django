from django.contrib.auth.models import BaseUserManager


class CustomUserManager(BaseUserManager):

    def create_user(self, phone, password=None, **extra_fields):

        if not phone:
            raise ValueError("Phone number is required.")

        phone = phone.strip()

        extra_fields.setdefault("role", "Customer")
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)

        user = self.model(
            phone=phone,
            **extra_fields
        )

        user.set_password(password)
        user.save(using=self._db)

        return user

    def create_superuser(self, phone, password=None, **extra_fields):

        extra_fields["role"] = "Admin"
        extra_fields["is_staff"] = True
        extra_fields["is_superuser"] = True
        extra_fields["is_active"] = True

        if not password:
            raise ValueError("Superuser must have a password.")

        return self.create_user(
            phone=phone,
            password=password,
            **extra_fields
        )

    def get_by_natural_key(self, phone):

        return self.get(phone=phone)