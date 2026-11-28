from rest_framework.decorators import api_view
from rest_framework.response import Response

from . import ml
from .serializers import ViajeSerializer


@api_view(["POST"])
def predecir(request):
    viaje = ViajeSerializer(data=request.data)
    viaje.is_valid(raise_exception=True)
    try:
        horas, meta = ml.predecir(viaje.validated_data)
    except ml.RutaDesconocida as error:
        return Response({"detail": str(error)}, status=400)
    except ml.ModeloNoDisponible as error:
        return Response({"detail": str(error)}, status=503)
    return Response({
        "horas_estimadas": round(horas, 1),
        "mae_horas": meta["mae_test"],
        "version_modelo": meta["version"],
        "datos_sinteticos": meta["datos_sinteticos"],
    })


@api_view(["GET"])
def info_modelo(request):
    try:
        _, _, meta = ml.cargar()
    except ml.ModeloNoDisponible as error:
        return Response({"detail": str(error)}, status=503)
    return Response(meta)
