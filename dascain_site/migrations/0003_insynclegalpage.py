# InsyncLegalPage table already created by voice_tutor.0023 — state-only move into dascain_site.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('dascain_site', '0002_dascaininsightpost_body_html_and_more'),
        ('voice_tutor', '0023_insynclegalpage'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[
                migrations.CreateModel(
                    name='InsyncLegalPage',
                    fields=[
                        ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                        ('slug', models.SlugField(max_length=80, unique=True)),
                        ('title', models.CharField(max_length=200)),
                        ('footer_label', models.CharField(help_text='Short link text in the InSync footer (e.g. Privacy, Cookies, Terms).', max_length=80)),
                        ('seo_title', models.CharField(blank=True, default='', max_length=255)),
                        ('meta_description', models.TextField(blank=True, default='')),
                        ('body_html', models.TextField(blank=True, default='', help_text='Full page content (HTML). Use the Summernote editor in admin.')),
                        ('sections', models.JSONField(blank=True, default=list, help_text='Optional fallback: list of {"heading": "...", "body": "..."} if body_html is empty.')),
                        ('is_active', models.BooleanField(default=True)),
                        ('show_in_footer', models.BooleanField(default=True)),
                        ('order', models.PositiveIntegerField(default=0)),
                        ('updated_at', models.DateTimeField(auto_now=True)),
                    ],
                    options={
                        'verbose_name': 'InSync Legal Page',
                        'verbose_name_plural': 'InSync Legal Pages',
                        'db_table': 'insync_legal_pages',
                        'ordering': ['order', 'slug'],
                    },
                ),
            ],
        ),
    ]