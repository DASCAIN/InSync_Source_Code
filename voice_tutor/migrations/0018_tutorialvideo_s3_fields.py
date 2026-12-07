from django.db import migrations, models
import voice_tutor.models


def backfill_existing_video_storage_backend(apps, schema_editor):
    TutorialVideo = apps.get_model('voice_tutor', 'TutorialVideo')
    for video in TutorialVideo.objects.all():
        src = (video.src or '').strip()
        lower_src = src.lower()
        if lower_src.startswith('http://') or lower_src.startswith('https://'):
            backend = 'external'
        elif src.startswith('/videos/') or src.startswith('videos/') or src.startswith('/static/'):
            backend = 'static'
        else:
            backend = 's3'
        if video.storage_backend != backend:
            video.storage_backend = backend
            video.save(update_fields=['storage_backend'])


class Migration(migrations.Migration):
    dependencies = [
        ('voice_tutor', '0017_codepatch_question_segments'),
    ]

    operations = [
        migrations.AddField(
            model_name='tutorialvideo',
            name='is_active',
            field=models.BooleanField(default=True),
        ),
        migrations.AddField(
            model_name='tutorialvideo',
            name='order',
            field=models.PositiveIntegerField(default=1),
        ),
        migrations.AddField(
            model_name='tutorialvideo',
            name='storage_backend',
            field=models.CharField(
                choices=[('s3', 'AWS S3'), ('static', 'Static Asset'), ('external', 'External URL')],
                default='s3',
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name='tutorialvideo',
            name='video_file',
            field=models.FileField(
                blank=True,
                max_length=500,
                null=True,
                storage=voice_tutor.models.get_video_storage,
                upload_to=voice_tutor.models.tutorial_video_upload_path,
            ),
        ),
        migrations.AlterField(
            model_name='tutorialvideo',
            name='src',
            field=models.CharField(blank=True, default='', max_length=500),
        ),
        migrations.AlterModelOptions(
            name='tutorialvideo',
            options={'ordering': ['order', 'id']},
        ),
        migrations.RunPython(
            backfill_existing_video_storage_backend,
            migrations.RunPython.noop,
        ),
    ]
