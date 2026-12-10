import os

from django.contrib.auth import password_validation
from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from users.models import User


class Command(BaseCommand):
    """Idempotently create or update the platform Super Admin account."""

    help = "Create or update a SUPER_ADMIN user from CLI flags or SEED_ADMIN_* environment variables."

    def add_arguments(self, parser):
        parser.add_argument("--username", default=os.environ.get("SEED_ADMIN_USERNAME", "admin"))
        parser.add_argument("--email", default=os.environ.get("SEED_ADMIN_EMAIL", ""))
        parser.add_argument("--mobile", default=os.environ.get("SEED_ADMIN_MOBILE", ""))
        parser.add_argument("--password", default=os.environ.get("SEED_ADMIN_PASSWORD", ""))

    def handle(self, *args, **options):
        username = (options["username"] or "").strip()
        email = (options["email"] or "").strip()
        mobile_raw = (options["mobile"] or "").strip()
        mobile = mobile_raw or None
        password = options["password"] or ""

        if not username:
            raise CommandError("Username cannot be empty.")
        if not email and not mobile:
            raise CommandError(
                "Provide at least --email / SEED_ADMIN_EMAIL or --mobile / SEED_ADMIN_MOBILE for SUPER_ADMIN login."
            )
        if not password:
            raise CommandError("Provide --password or set SEED_ADMIN_PASSWORD in the environment.")

        existing = User.objects.filter(username=username).first()
        try:
            password_validation.validate_password(password, user=existing)
        except DjangoValidationError as exc:
            raise CommandError("; ".join(exc.messages)) from exc

        with transaction.atomic():
            user, created = User.objects.update_or_create(
                username=username,
                defaults={
                    "email": email,
                    "mobile_number": mobile,
                    "role": User.Role.SUPER_ADMIN,
                    "is_staff": True,
                    "is_superuser": True,
                    "is_active": True,
                },
            )
            user.set_password(password)
            user.save()

        verb = "Created" if created else "Updated"
        login_id = email or mobile
        self.stdout.write(self.style.SUCCESS(f"{verb} SUPER_ADMIN '{user.username}' (login: {login_id})."))
