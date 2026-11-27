# Task 3: adds an item category to lost and found posts.
# Existing posts receive the "Other" category.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="itempost",
            name="category",
            field=models.CharField(
                choices=[
                    ("BAGS", "Bags"),
                    ("ELECTRONICS", "Electronics"),
                    ("CLOTHING", "Clothing"),
                    ("IDS_CARDS", "IDs/Cards"),
                    ("ACCESSORIES", "Accessories"),
                    ("SCHOOL_SUPPLIES", "School Supplies"),
                    ("OTHER", "Other"),
                ],
                db_index=True,
                default="OTHER",
                max_length=20,
            ),
        ),
    ]
