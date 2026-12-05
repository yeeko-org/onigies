"""Status NOT NULL en los participantes del flujo de la app: rellena con
el default del grupo las filas que lo tuvieran vacío y cambia la columna.
"""
import django.db.models.deletion
from django.db import migrations, models

from flow.migration_helpers import fill_missing_status


def fill_status(apps, schema_editor) -> None:
    fill_missing_status(apps, schema_editor, ['example.goodpracticepackage', 'example.goodpractice'])


class Migration(migrations.Migration):

    dependencies = [
        ('contenttypes', '0002_remove_content_type_name'),
        ('flow', '0011_status_ruling_editable_comment_protected'),
        ('example', '0011_alter_feature_options_and_more'),
    ]

    operations = [
        migrations.RunPython(
            fill_status, migrations.RunPython.noop, elidable=False),
        migrations.AlterField(
            model_name='goodpracticepackage',
            name='status',
            field=models.ForeignKey(blank=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='flow.status'),
        ),
        migrations.AlterField(
            model_name='goodpractice',
            name='status',
            field=models.ForeignKey(blank=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='flow.status'),
        ),
    ]
