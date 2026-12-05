"""Respuesta de error con la lista de motivos del motor de flujo."""
from rest_framework import status as http_status
from rest_framework.response import Response


def errors_response(errors: list[str],
                    status: int = http_status.HTTP_400_BAD_REQUEST
                    ) -> Response:
    """`{'detail': …}` con los motivos de un rechazo: el texto solo si es
    uno, la lista si son varios (el frontend acepta las dos formas)."""
    return Response(
        {'detail': errors[0] if len(errors) == 1 else errors},
        status=status)
