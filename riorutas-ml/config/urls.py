from django.urls import path

from prediccion import views

urlpatterns = [
    path("api/predecir/", views.predecir),
    path("api/modelo/", views.info_modelo),
]

# En T08 se agregará el router de vision aquí, sin borrar estas rutas:
# from rest_framework.routers import DefaultRouter
# from vision.views import ClasificacionViewSet
# router = DefaultRouter()
# router.register("api/clasificaciones", ClasificacionViewSet)
# urlpatterns += router.urls
