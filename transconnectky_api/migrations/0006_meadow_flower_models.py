# Generated manually for Meadow flower models

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('transconnectky_api', '0005_resourcereview_resourcerecommendation'),
    ]

    operations = [
        migrations.CreateModel(
            name='MeadowFlower',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=200)),
                ('flower_type', models.CharField(
                    choices=[
                        ('say_hi', 'Say Hi'),
                        ('daisy', 'Daisy'),
                        ('sunflower', 'Sunflower'),
                        ('tulip', 'Tulip'),
                        ('rose', 'Rose'),
                        ('lavender', 'Lavender'),
                        ('lily', 'Lily'),
                    ],
                    default='daisy',
                    max_length=20,
                )),
                ('is_permanent', models.BooleanField(default=False, help_text="Permanent flowers (e.g. 'Say Hi') are never auto-deleted.")),
                ('position_x', models.FloatField(default=50.0)),
                ('position_y', models.FloatField(default=50.0)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('last_activity_at', models.DateTimeField(auto_now_add=True)),
                ('creator', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='meadow_flowers',
                    to=settings.AUTH_USER_MODEL,
                )),
            ],
            options={
                'ordering': ['-is_permanent', '-last_activity_at'],
            },
        ),
        migrations.CreateModel(
            name='MeadowFlowerComment',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('content', models.CharField(max_length=500)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('flower', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='comments',
                    to='transconnectky_api.meadowflower',
                )),
                ('user', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='meadow_comments',
                    to=settings.AUTH_USER_MODEL,
                )),
            ],
            options={
                'ordering': ['created_at'],
            },
        ),
    ]
