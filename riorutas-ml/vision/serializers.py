import math

from rest_framework import serializers

from .models import Clasificacion


class ClasificacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Clasificacion
        fields = ["id", "categoria", "confianza", "fecha_hora", "origen"]
        read_only_fields = ["id", "fecha_hora"]

    def validate_confianza(self, valor):
        if not math.isfinite(valor):
            raise serializers.ValidationError("La confianza debe ser un número entre 0 y 1.")
        return valor
