"""Status NOT NULL en los participantes del flujo de la app: rellena con
el default del grupo las filas que lo tuvieran vacío y cambia la columna.
"""
import django.db.models.deletion
from django.db import migrations, models

from flow.migration_helpers import fill_missing_status


def fill_status(apps, schema_editor) -> None:
    fill_missing_status(apps, schema_editor, ['survey.axisvalue', 'survey.generalpackage', 'survey.generalgroupresponse'])


class Migration(migrations.Migration):

    dependencies = [
        ('contenttypes', '0002_remove_content_type_name'),
        ('flow', '0011_status_ruling_editable_comment_protected'),
        ('survey', '0011_remove_axisvalue_status_register_and_more'),
    ]

    operations = [
        migrations.RunPython(
            fill_status, migrations.RunPython.noop, elidable=False),
        migrations.AlterField(
            model_name='axisvalue',
            name='status',
            field=models.ForeignKey(blank=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='flow.status'),
        ),
        migrations.AlterField(
            model_name='generalpackage',
            name='status',
            field=models.ForeignKey(blank=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='flow.status'),
        ),
        migrations.AlterField(
            model_name='generalgroupresponse',
            name='status',
            field=models.ForeignKey(blank=True, on_delete=django.db.models.deletion.PROTECT, related_name='+', to='flow.status'),
        ),
    ]
