# Model moved to dascain_site — do not drop insync_legal_pages table.

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('voice_tutor', '0023_insynclegalpage'),
        ('dascain_site', '0003_insynclegalpage'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[
                migrations.DeleteModel(
                    name='InsyncLegalPage',
                ),
            ],
        ),
    ]