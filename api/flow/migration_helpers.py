"""Pasos de datos que comparten las migraciones de los participantes."""


def fill_missing_status(apps, schema_editor, labels: list[str]) -> None:
    """Asigna el default de su grupo a los participantes sin status, antes
    de volver la columna NOT NULL. Truena si un modelo con huecos no tiene
    default sembrado: la migración no inventa un status."""
    Status = apps.get_model('flow', 'Status')
    ContentType = apps.get_model('contenttypes', 'ContentType')
    filled = False
    for label in labels:
        app_label, model_name = label.split('.')
        missing = apps.get_model(app_label, model_name).objects.filter(
            status__isnull=True)
        if not missing.exists():
            continue
        content_type = ContentType.objects.get(
            app_label=app_label, model=model_name)
        default = Status.objects.filter(
            is_default=True, applicable_models=content_type).first()
        if default is None:
            raise RuntimeError(
                f'{label}: hay filas sin status y no hay status default '
                'sembrado para el modelo; corre seed_flow antes.')
        missing.update(status=default)
        filled = True
    if filled and schema_editor.connection.vendor == 'postgresql':
        # Las FK de Postgres son diferibles: sin esto, el ALTER TABLE que
        # sigue choca con los chequeos pendientes del UPDATE.
        schema_editor.execute('SET CONSTRAINTS ALL IMMEDIATE')
