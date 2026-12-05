"""
Formato de serialización `json_sorted_m2m` para el historial de
respuestas (django-reversion, `answer.history`).

Es el JSON de Django con una sola diferencia: los ids de cada M2M salen
ordenados. Django los escribe en el orden de la consulta del manager
(`Sector.Meta.ordering = ['order']`, con empates), y reversion compara
esas listas tal cual con `ignore_duplicates`: el mismo conjunto de
sectores en otro orden fabricaría una versión falsa.
"""
from django.core.serializers.json import Deserializer  # noqa: F401
from django.core.serializers.json import Serializer as JsonSerializer


class Serializer(JsonSerializer):
    def handle_m2m_field(self, obj, field) -> None:
        super().handle_m2m_field(obj, field)
        if field.name in self._current:
            self._current[field.name].sort()
