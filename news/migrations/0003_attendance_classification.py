from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("news", "0002_workplace_access")]
    operations = [
        migrations.AlterField(
            model_name="accesslog",
            name="event",
            field=models.CharField(
                choices=[
                    ("present", "At workplace — present"),
                    ("outside", "Outside workplace — absent"),
                    ("granted", "Legacy: access granted"),
                    ("inaccurate", "Location accuracy insufficient"),
                    ("denied", "Location permission denied"),
                    ("invalid_link", "Invalid or revoked link"),
                    ("expired", "Expired link"),
                    ("missing_location", "Location unavailable"),
                ],
                max_length=24,
            ),
        ),
    ]
