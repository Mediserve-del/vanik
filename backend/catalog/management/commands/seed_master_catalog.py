import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from catalog.models import MasterProduct
from catalog.serializers import MasterProductSerializer, prepare_master_product_payload


class Command(BaseCommand):
    """Idempotently load Master Catalog products from a JSON file into database + configured storage."""

    help = "Seed MasterProduct entries from a JSON array (or {'products': [...]}) file."

    def add_arguments(self, parser):
        parser.add_argument("--file", required=True, help="Path to the JSON catalog file.")
        parser.add_argument(
            "--update-existing",
            action="store_true",
            help="Update matching MasterProduct records (matched case-insensitively by name) instead of skipping.",
        )

    def handle(self, *args, **options):
        file_path = Path(options["file"])
        if not file_path.is_file():
            raise CommandError(f"Catalog file not found: {file_path}")

        try:
            parsed = json.loads(file_path.read_text(encoding="utf-8"))
        except Exception as exc:
            raise CommandError(f"Failed to parse JSON file: {exc}") from exc

        if isinstance(parsed, list):
            items = parsed
        elif isinstance(parsed, dict):
            items = parsed.get("products") or parsed.get("results") or []
        else:
            items = []

        if not isinstance(items, list) or not items:
            raise CommandError("JSON file must contain a non-empty array or {'products': [...]} list.")

        update_existing = options["update_existing"]
        created_count = 0
        updated_count = 0
        skipped_count = 0
        error_count = 0

        for idx, raw_item in enumerate(items):
            if not isinstance(raw_item, dict):
                continue
            item_data = prepare_master_product_payload(raw_item)
            name = (item_data.get("name") or "").strip()
            existing = MasterProduct.objects.filter(name__iexact=name).first() if name else None

            if existing and not update_existing:
                skipped_count += 1
                continue

            serializer = MasterProductSerializer(instance=existing, data=item_data)
            if serializer.is_valid():
                serializer.save()
                if existing:
                    updated_count += 1
                else:
                    created_count += 1
            else:
                error_count += 1
                self.stderr.write(f"Item #{idx} ({name}): {serializer.errors}")

        self.stdout.write(
            self.style.SUCCESS(
                f"Master catalog seed finished: {created_count} created, "
                f"{updated_count} updated, {skipped_count} skipped, {error_count} failed."
            )
        )
