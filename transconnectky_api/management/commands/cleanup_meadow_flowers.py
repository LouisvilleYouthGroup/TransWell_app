"""
Management command to clean up expired Meadow flowers.
Deletes non-permanent flowers whose last_activity_at is older than 24 hours.
Run via cron or Celery beat:  python manage.py cleanup_meadow_flowers
"""

from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta

from transconnectky_api.models import MeadowFlower


class Command(BaseCommand):
    help = 'Delete temporary Meadow flowers with no activity in the last 24 hours.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--hours',
            type=int,
            default=24,
            help='Inactivity threshold in hours (default: 24)',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be deleted without actually deleting.',
        )

    def handle(self, *args, **options):
        hours = options['hours']
        dry_run = options['dry_run']
        cutoff = timezone.now() - timedelta(hours=hours)

        expired = MeadowFlower.objects.filter(
            is_permanent=False,
            last_activity_at__lt=cutoff,
        )

        count = expired.count()

        if dry_run:
            self.stdout.write(
                self.style.WARNING(f'[DRY RUN] Would delete {count} expired flower(s).')
            )
            for f in expired:
                self.stdout.write(f'  - "{f.title}" (last active: {f.last_activity_at})')
        else:
            # CASCADE deletes all MeadowFlowerComment rows too
            expired.delete()
            self.stdout.write(
                self.style.SUCCESS(f'Deleted {count} expired flower(s) and their comments.')
            )
