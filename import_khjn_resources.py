import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from transconnectky_api.models import CustomUser, Resource


class Command(BaseCommand):
    help = "Import or update KHJN resources from khjn_resources.json"

    def add_arguments(self, parser):
        parser.add_argument(
            "--file",
            type=str,
            help="Optional path to JSON file. Defaults to khjn_resources.json in import_data/",
        )

    def handle(self, *args, **options):
        # Resolve default JSON path relative to app directory
        if options.get("file"):
            json_path = Path(options["file"]).expanduser().resolve()
        else:
            # commands/ -> management/ -> transconnectky_api/
            app_root = Path(__file__).resolve().parents[2]
            json_path = app_root / "import_data" / "khjn_resources.json"

        if not json_path.exists():
            raise CommandError(f"JSON file not found at {json_path}")

        self.stdout.write(f"Loading resources from {json_path} ...")

        try:
            data = json.loads(json_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise CommandError(f"Failed to parse JSON: {exc}")

        if not isinstance(data, list):
            raise CommandError("JSON root must be a list of resources")

        # All imported resources will belong to the fixed 'admin' user
        try:
            owner = CustomUser.objects.get(username="admin")
        except CustomUser.DoesNotExist:
            raise CommandError("CustomUser with username 'admin' does not exist")

        created = 0
        updated = 0

        with transaction.atomic():
            for entry in data:
                # Expect at minimum a name and url; description/provider/tags optional
                name = (entry.get("name") or "").strip()
                url = (entry.get("url") or "").strip()

                if not name and not url:
                    # Skip obviously invalid rows rather than failing entire import
                    continue

                description = (entry.get("description") or "").strip()
                provider = (entry.get("provider") or "").strip()
                type_ = (entry.get("type") or "").strip() or "link"
                public = entry.get("public", True)

                # Use (user, name, url) as a natural key for idempotency
                lookup = {"user": owner, "name": name}
                if url:
                    lookup["url"] = url

                obj, was_created = Resource.objects.get_or_create(
                    **lookup,
                    defaults={
                        "description": description,
                        "provider": provider,
                        "type": type_,
                        "public": public,
                    },
                )

                if was_created:
                    created += 1
                else:
                    # Update mutable fields for existing records
                    obj.description = description or obj.description
                    obj.provider = provider or obj.provider
                    obj.type = type_ or obj.type
                    obj.public = public
                    updated += 1

                # Handle tags via django-taggit
                raw_tags = entry.get("tags") or []
                if isinstance(raw_tags, str):
                    # Allow comma/semicolon separated strings
                    tag_list = [t.strip() for t in raw_tags.replace(";", ",").split(",") if t.strip()]
                else:
                    tag_list = [str(t).strip() for t in raw_tags if str(t).strip()]

                if tag_list:
                    obj.tags.set(tag_list)

                obj.save()

        self.stdout.write(self.style.SUCCESS(
            f"Import complete. Created {created} resources, updated {updated} resources."
        ))
