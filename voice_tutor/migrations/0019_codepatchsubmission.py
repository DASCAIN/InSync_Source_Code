from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [('voice_tutor', '0018_tutorialvideo_s3_fields')]

    operations = [
        migrations.CreateModel(
            name='CodePatchSubmission',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('answers', models.JSONField()),
                ('submitted_at', models.DateTimeField(auto_now_add=True)),
                ('patch', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='voice_tutor.codepatch')),
                ('student', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='voice_tutor.userprofile')),
            ],
            options={'constraints': [
                models.UniqueConstraint(fields=('patch', 'student'), name='one_code_patch_submission_per_student')
            ]},
        ),
    ]
