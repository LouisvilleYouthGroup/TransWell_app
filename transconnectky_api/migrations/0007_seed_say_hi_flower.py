# Data migration: Create the permanent "Say Hi" flower

from django.db import migrations


def create_say_hi_flower(apps, schema_editor):
    """Ensure there is always a permanent 'Say Hi' flower in The Meadow."""
    MeadowFlower = apps.get_model('transconnectky_api', 'MeadowFlower')
    CustomUser = apps.get_model('transconnectky_api', 'CustomUser')

    # If there's already a permanent flower, skip
    if MeadowFlower.objects.filter(is_permanent=True).exists():
        return

    # Use the first admin/superuser, or first user if none exists
    admin = CustomUser.objects.filter(is_superuser=True).first()
    if not admin:
        admin = CustomUser.objects.first()
    if not admin:
        # No users yet — will be created on first login/seed
        return

    MeadowFlower.objects.create(
        title='Say Hi!',
        flower_type='say_hi',
        creator=admin,
        is_permanent=True,
        position_x=50.0,
        position_y=65.0,
    )


def reverse(apps, schema_editor):
    MeadowFlower = apps.get_model('transconnectky_api', 'MeadowFlower')
    MeadowFlower.objects.filter(is_permanent=True, title='Say Hi!').delete()


class Migration(migrations.Migration):

    dependencies = [
        ('transconnectky_api', '0006_meadow_flower_models'),
    ]

    operations = [
        migrations.RunPython(create_say_hi_flower, reverse),
    ]
