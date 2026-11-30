from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Clasificacion(models.Model):
    categoria = models.CharField(
        max_length=6,
        choices=[("lancha", "Lancha"), ("rapido", "Rápido"), ("ferry", "Ferry"), ("otro", "Otro")],
    )
    confianza = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(1)])
    fecha_hora = models.DateTimeField(auto_now_add=True)
    origen = models.CharField(max_length=7, choices=[("web", "Web"), ("android", "Android")])

    class Meta:
        ordering = ["-fecha_hora", "-id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(confianza__gte=0, confianza__lte=1),
                name="vision_confianza_entre_cero_y_uno",
            ),
        ]
