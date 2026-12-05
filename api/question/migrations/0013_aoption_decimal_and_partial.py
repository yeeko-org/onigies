from decimal import Decimal

from django.db import migrations, models

# La escala A pasa a decimal (los enteros 1 y 0 se convierten a 1.00 y
# 0.00) y gana «Parcialmente» = .5 (adr-0033). Escribe una sola fila,
# solo si no existe ya una opción con ese valor.
PARTIAL = Decimal('0.5')


def add_partial_option(apps, schema_editor) -> None:
    AOption = apps.get_model('question', 'AOption')
    AOption.objects.get_or_create(
        value=PARTIAL, defaults={'text': 'Parcialmente'})


def remove_partial_option(apps, schema_editor) -> None:
    # Si alguna respuesta ya la usa, la FK de la base frena la reversión:
    # volver a enteros convertiría .5 en 1 en silencio.
    AOption = apps.get_model('question', 'AOption')
    AOption.objects.filter(value=PARTIAL).delete()
    # El AlterField de vuelta toca la misma tabla en la misma transacción:
    # Postgres no altera una tabla con disparadores de FK pendientes.
    if schema_editor.connection.vendor == 'postgresql':
        schema_editor.execute('SET CONSTRAINTS ALL IMMEDIATE')


class Migration(migrations.Migration):

    dependencies = [
        ('question', '0012_alter_generalquestion_options'),
    ]

    operations = [
        migrations.AlterField(
            model_name='aoption',
            name='value',
            field=models.DecimalField(decimal_places=2, max_digits=3),
        ),
        migrations.RunPython(add_partial_option, remove_partial_option),
    ]
