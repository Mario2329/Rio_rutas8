from django.test import SimpleTestCase
from rest_framework.test import APIClient


class PrediccionTests(SimpleTestCase):
    def setUp(self):
        self.api = APIClient()
        self.viaje = {
            "origen": "Iquitos", "destino": "Requena", "tipo_embarcacion": "rapido",
            "sentido": "surcada", "temporada": "vaciante", "distancia_km": 200,
        }

    def test_modelo_y_prediccion(self):
        respuesta = self.api.get("/api/modelo/")
        self.assertEqual(respuesta.status_code, 200)
        meta = respuesta.json()
        self.assertIn(
            {"origen": "iquitos", "destino": "requena", "tipo_embarcacion": "rapido"},
            meta["combinaciones_entrenamiento"],
        )
        respuesta = self.api.post("/api/predecir/", self.viaje, format="json")
        self.assertEqual(respuesta.status_code, 200)
        prediccion = respuesta.json()
        self.assertGreater(prediccion["horas_estimadas"], 0)
        self.assertEqual(prediccion["version_modelo"], meta["version"])
        self.assertEqual(prediccion["mae_horas"], meta["mae_test"])
        self.assertEqual(prediccion["datos_sinteticos"], meta["datos_sinteticos"])

    def test_rechaza_viajes_invalidos(self):
        for cambios in (
            {"destino": "Lima"}, {"tipo_embarcacion": "lancha"},
            {"tipo_embarcacion": "ferry"}, {"sentido": "norte"},
            {"distancia_km": 0}, {"distancia_km": 3001}, {"origen": ""},
        ):
            with self.subTest(cambios=cambios):
                respuesta = self.api.post("/api/predecir/", self.viaje | cambios, format="json")
                self.assertEqual(respuesta.status_code, 400)
                self.assertNotIn("horas_estimadas", respuesta.json())
