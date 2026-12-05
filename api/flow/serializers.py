"""Serializers del motor de flujo."""
from django.contrib.contenttypes.models import ContentType
from django.core.files.uploadedfile import UploadedFile
from django.urls import reverse
from rest_framework import serializers

from flow.models import Attachment, FlowEvent, Status

MAX_ATTACHMENT_SIZE = 30 * 1024 * 1024


class StatusSerializer(serializers.ModelSerializer):
    """Status completo para el catálogo."""
    next_statuses = serializers.SlugRelatedField(
        many=True, read_only=True, slug_field='name')
    valid_child_statuses = serializers.SlugRelatedField(
        many=True, read_only=True, slug_field='name')
    applicable_models = serializers.SerializerMethodField()
    # Destinos de la válvula de admin del grupo del status: los mismos para
    # todo el grupo, porque el conjunto del grupo no depende del origen; el
    # cliente resta el actual y sus `next_statuses`. Viaja por status para
    # leerse como `next_statuses`; el cliente lo cruza con
    # `applicable_models` y solo recalcula la regla como respaldo ante un
    # catálogo anterior a este campo (hasta que API y Netlify estén
    # desplegados).
    admin_targets = serializers.SerializerMethodField()

    class Meta:
        model = Status
        fields = '__all__'

    def get_applicable_models(self, obj) -> list[str]:
        return list(
            obj.applicable_models.values_list('app_label', 'model'))

    def get_admin_targets(self, obj) -> list[str]:
        from flow.services import admin_target_names

        # Una consulta por grupo y no por status: la caché vive en el
        # contexto, que comparten los hijos de un `many=True`.
        cache = self.context.setdefault('_admin_targets', {})
        if obj.group not in cache:
            cache[obj.group] = admin_target_names(obj.group)
        return cache[obj.group]


class AttachmentSerializer(serializers.ModelSerializer):
    """Adjunto de un objeto del flujo.

    Se anida tanto en FlowEvent como en los serializers de detalle de
    los targets (`flow_attachments`). `uploaded_by` viaja como pk: el
    front resuelve el nombre con su catálogo de usuarias, igual que con
    `FlowEvent.user`.
    """
    name = serializers.SerializerMethodField()
    url = serializers.SerializerMethodField()

    class Meta:
        model = Attachment
        fields = ['id', 'name', 'url', 'uploaded_by', 'created_at']

    def get_name(self, obj) -> str:
        """Nombre visible: solo el archivo, sin la ruta de subida."""
        return obj.file.name.rsplit('/', 1)[-1] if obj.file else ''

    def get_url(self, obj) -> str | None:
        """URL del endpoint de descarga, nunca la del archivo.

        En S3 el bucket es privado y `file.url` es una URL firmada que
        caduca; el endpoint la vuelve a firmar en cada descarga y de
        paso revalida quién puede leer el adjunto.
        """
        if not obj.file:
            return None
        content_type = ContentType.objects.get_for_id(obj.content_type_id)
        path = reverse('flow-attachment-download', args=[
            content_type.app_label, content_type.model,
            obj.object_id, obj.pk,
        ])
        request = self.context.get('request')
        return request.build_absolute_uri(path) if request else path


class AttachmentUploadSerializer(serializers.Serializer):
    """Payload de subida de un adjunto (multipart).

    No se valida extensión ni content-type a propósito: la evidencia de
    una IES llega en formatos impredecibles y filtrarlos bloquearía
    entregas legítimas. El único tope es el tamaño.
    """
    file = serializers.FileField()

    def validate_file(self, value: UploadedFile) -> UploadedFile:
        if value.size > MAX_ATTACHMENT_SIZE:
            raise serializers.ValidationError(
                "El archivo supera el límite de 30 MB.")
        return value


class FlowEventSerializer(serializers.ModelSerializer):
    """Evento del timeline (cambio de status o comentario puro); `kind`
    dice qué puerta lo escribió (`flow.models.EVENT_KIND_CHOICES`)."""
    attachments = AttachmentSerializer(many=True, read_only=True)

    class Meta:
        model = FlowEvent
        fields = [
            'id', 'kind', 'from_status', 'to_status',
            'user', 'comment', 'created_at', 'attachments',
        ]


class TransitionRequestSerializer(serializers.Serializer):
    """Payload para ejecutar una transición."""
    target_status = serializers.CharField()
    comment = serializers.CharField(
        required=False, allow_blank=True, default='')

    def validate_target_status(self, value: str) -> Status:
        try:
            return Status.objects.get(name=value)
        except Status.DoesNotExist:
            raise serializers.ValidationError(
                f"Status '{value}' no existe.")


class CommentSerializer(serializers.Serializer):
    """Payload para agregar un comentario puro al timeline."""
    comment = serializers.CharField(min_length=1)


class AdminTransitionRequestSerializer(TransitionRequestSerializer):
    """Payload de la válvula de admin: el comentario es obligatorio."""
    comment = serializers.CharField(min_length=1)
