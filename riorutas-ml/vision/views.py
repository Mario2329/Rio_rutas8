from rest_framework.generics import ListCreateAPIView

from .models import Clasificacion
from .serializers import ClasificacionSerializer


class Clasificaciones(ListCreateAPIView):
    queryset = Clasificacion.objects.all()
    serializer_class = ClasificacionSerializer
