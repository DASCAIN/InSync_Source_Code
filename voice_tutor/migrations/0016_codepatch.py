from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [('voice_tutor', '0015_assignment_oral_defense_config')]
    operations = [
        migrations.CreateModel(
            name='CodePatch',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('question', models.TextField()),
                ('segments', models.JSONField()),
                ('assignment', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE,
                                                    related_name='code_patch', to='voice_tutor.assignment')),
            ],
        ),
    ]
