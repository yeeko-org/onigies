"""
Upsert por clave natural de una lista anidada (`many=True`).

Regla vigente en toda la captura (cp y generales): las filas que llegan
se crean o actualizan por su clave natural dentro del padre, y las que
no llegan se quedan como están —nunca se borra por omisión—, porque la
IES captura en varias sesiones y el frontend manda solo lo que cambió.

El hijo declara en su clase:
- `upsert_key`: el campo de la clave natural (`question`, `sector`…).
- `duplicate_message`: el error si la lista repite una clave.
- opcionalmente `upsert_row(obj, data, m2m, created)` para su propia
  lógica de guardado (p.ej. limpiar valores o el dictamen); el default
  asigna, guarda y fija los M2M.

El padre llama `self.fields[<lista>].upsert({<fk al padre>: instancia},
filas)` dentro de su propia transacción.
"""
from django.db import models
from rest_framework import serializers


class KeyedUpsertListSerializer(serializers.ListSerializer):
    """`list_serializer_class` de los hijos que se guardan por upsert."""

    def validate(self, attrs: list) -> list:
        key = self.child.upsert_key
        if any(key not in row for row in attrs):
            raise serializers.ValidationError(
                f'Cada fila debe traer `{key}`.')
        keys = [row[key] for row in attrs]
        if len(keys) != len(set(keys)):
            raise serializers.ValidationError(self.child.duplicate_message)
        return attrs

    def upsert(self, parent: dict, rows: list[dict]) -> list[models.Model]:
        """Crea o actualiza cada fila por (padre, clave); devuelve las
        instancias en el orden recibido."""
        model = self.child.Meta.model
        key = self.child.upsert_key
        m2m_names = {field.name for field in model._meta.many_to_many}
        saved = []
        for row in rows:
            data = {k: v for k, v in row.items() if k != 'id'}
            lookup = {**parent, key: data.pop(key)}
            m2m = {name: data.pop(name) for name in list(data)
                   if name in m2m_names}
            obj = model.objects.filter(**lookup).first()
            created = obj is None
            if created:
                obj = model(**lookup)
            self.child.upsert_row(obj, data, m2m, created)
            saved.append(obj)
        return saved


class KeyedUpsertChildMixin:
    """Lado del hijo: la clave, el mensaje y el guardado por fila."""
    upsert_key: str = ''
    duplicate_message: str = 'Hay filas repetidas en la lista.'

    def upsert_row(self, obj: models.Model, data: dict, m2m: dict,
                   created: bool) -> None:
        for name, value in data.items():
            setattr(obj, name, value)
        obj.save()
        for name, value in m2m.items():
            getattr(obj, name).set(value)
