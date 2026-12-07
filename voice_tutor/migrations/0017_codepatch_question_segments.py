from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('voice_tutor', '0016_codepatch')]
    operations = [
        migrations.AddField(
            model_name='codepatch',
            name='question_segments',
            field=models.JSONField(default=list, blank=True),
        ),
    ]
