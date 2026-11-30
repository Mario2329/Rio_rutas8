from django.urls import path

from prediccion import views
from vision.views import Clasificaciones

urlpatterns = [
    path("api/predecir/", views.predecir),
    path("api/modelo/", views.info_modelo),
    path("api/clasificaciones/", Clasificaciones.as_view(), name="clasificaciones"),
]
