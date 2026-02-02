from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [
        ("news", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="CategoryTranslation",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("lang", models.CharField(choices=[("en","English"),("bn","Bangla"),("hi","Hindi"),("ur","Urdu"),("zh","Chinese"),("ja","Japanese")], db_index=True, max_length=5)),
                ("name", models.CharField(max_length=120)),
                ("description", models.TextField(blank=True)),
                ("category", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="translations", to="news.category")),
            ],
            options={"ordering": ("lang",), "unique_together": {("category", "lang")}},
        ),
        migrations.CreateModel(
            name="TagTranslation",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("lang", models.CharField(choices=[("en","English"),("bn","Bangla"),("hi","Hindi"),("ur","Urdu"),("zh","Chinese"),("ja","Japanese")], db_index=True, max_length=5)),
                ("name", models.CharField(max_length=60)),
                ("tag", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="translations", to="news.tag")),
            ],
            options={"ordering": ("lang",), "unique_together": {("tag", "lang")}},
        ),
        migrations.CreateModel(
            name="ArticleTranslation",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("lang", models.CharField(choices=[("en","English"),("bn","Bangla"),("hi","Hindi"),("ur","Urdu"),("zh","Chinese"),("ja","Japanese")], db_index=True, max_length=5)),
                ("title", models.CharField(max_length=240)),
                ("excerpt", models.TextField(blank=True)),
                ("content", models.TextField()),
                ("article", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="translations", to="news.article")),
            ],
            options={"ordering": ("lang",), "unique_together": {("article", "lang")}},
        ),
        migrations.CreateModel(
            name="PageTranslation",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("lang", models.CharField(choices=[("en","English"),("bn","Bangla"),("hi","Hindi"),("ur","Urdu"),("zh","Chinese"),("ja","Japanese")], db_index=True, max_length=5)),
                ("title", models.CharField(max_length=200)),
                ("content", models.TextField()),
                ("page", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="translations", to="news.page")),
            ],
            options={"ordering": ("lang",), "unique_together": {("page", "lang")}},
        ),
    ]
