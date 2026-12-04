import json
import logging

from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_http_methods
from rest_framework import generics
from rest_framework.decorators import api_view
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from database.models import Servicio, Modulo, ConceptoFacturacion
from .serializers import ServicioSerializer, ConceptoFacturacionSerializer
from cle_backend.permissions import IsServiciosTecnologicos

logger = logging.getLogger(__name__)


class ServicioListView(generics.ListCreateAPIView):
    queryset = Servicio.objects.all()
    serializer_class = ServicioSerializer

class ServicioDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Servicio.objects.all()
    serializer_class = ServicioSerializer

def obtener_todos_los_aranceles(request):
    aranceles = Servicio.objects.all()  # Obtener todos los aranceles desde la base de datos
    serializer = ServicioSerializer(aranceles, many=True)  # Serializar los aranceles
    return JsonResponse(serializer.data, safe=False)  # Devolver los aranceles en formato JSON

@api_view(['GET'])
def obtener_modulo(request):
    try:
        modulo = Modulo.obtener_ultimo_modulo()
        return JsonResponse({'valor': modulo.valor, 'fecha': modulo.fecha.isoformat()})
    except Modulo.DoesNotExist:
        return JsonResponse({'error': 'No se encontró ningún módulo'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@api_view(['GET'])
def historial_modulo(request):
    historial = Modulo.objects.order_by('-fecha')[:100]
    data = [
        {'valor': m.valor, 'fecha': m.fecha.isoformat(), 'usuario': m.usuario or ''}
        for m in historial
    ]
    return JsonResponse(data, safe=False)

class ConceptoFacturacionListCreate(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        conceptos = ConceptoFacturacion.objects.all()
        serializer = ConceptoFacturacionSerializer(conceptos, many=True)
        return Response(serializer.data)

    def post(self, request):
        if not IsServiciosTecnologicos().has_permission(request, self):
            return Response({'error': 'Sin permiso.'}, status=403)
        serializer = ConceptoFacturacionSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)


class ConceptoFacturacionDetail(APIView):
    permission_classes = [IsAuthenticated, IsServiciosTecnologicos]

    def patch(self, request, pk):
        concepto = get_object_or_404(ConceptoFacturacion, pk=pk)
        serializer = ConceptoFacturacionSerializer(concepto, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)

    def delete(self, request, pk):
        concepto = get_object_or_404(ConceptoFacturacion, pk=pk)
        concepto.delete()
        return Response(status=204)


@api_view(['POST'])
def actualizar_modulo(request):
    rol = getattr(getattr(request.user, 'userprofile', None), 'rol', None)
    if rol not in ('administracion', 'direccion', 'servicios_tecnologicos'):
        return JsonResponse({'error': 'No tiene permisos para actualizar el módulo.'}, status=403)

    try:
        nuevo_valor = int(request.data.get('nuevo_valor', 1000))
        username = request.user.username if request.user.is_authenticated else ''
        Modulo.objects.create(valor=nuevo_valor, usuario=username)
        return JsonResponse({'mensaje': 'Valor actualizado', 'nuevo_valor': nuevo_valor})
    except ValueError:
        return JsonResponse({'error': 'Valor no válido'}, status=400)
    except Exception:
        logger.exception("Error en actualizar_modulo")
        return JsonResponse({'error': 'Error interno del servidor.'}, status=500)

