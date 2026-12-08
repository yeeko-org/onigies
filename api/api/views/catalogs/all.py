from django.db.models import Q
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions

from ies.models import User
from flow.models import ROLE_CHOICES
from ps_schema.models import LEVEL_CHOICES
from ps_schema.registry import catalog_registry, collection_registry
from api.views.auth.serializers import (
    UserProfileSerializer, UserTrimmedSerializer)


class CatalogsView(APIView):
    permission_classes = (permissions.AllowAny,)

    def get(self, request):
        catalogs = {
            "levels": [
                {"key_name": k, "name": v} for k, v in LEVEL_CHOICES],
            "flow_roles": dict(ROLE_CHOICES),
            "collections": (
                collection_registry.get_collections_data()
                + catalog_registry.get_collections_data()
            ),
            "filter_groups": list(catalog_registry.iter_filter_group_data()),
        }
        # Dump de catálogos por snake_name (institution, period, axis, ...).
        catalogs.update(catalog_registry.get_catalog_dump())
        if request.user.is_authenticated:
            # Administración también: firma eventos del flujo (válvula,
            # reparaciones de datos) y el timeline necesita su nombre.
            reviewer_users = User.objects.filter(
                Q(reviewer=True) | Q(is_superuser=True) | Q(is_staff=True))
            if request.user.institution:
                ies_users = User.objects.filter(
                    institution=request.user.institution)
            else:
                ies_users = User.objects.filter(institution__isnull=False)
            all_users = (reviewer_users | ies_users).distinct()
            serializer_class = (
                UserTrimmedSerializer if request.user.institution
                else UserProfileSerializer)
            catalogs["user"] = serializer_class(all_users, many=True).data
        else:
            catalogs["institution"] = []
        return Response(catalogs)
