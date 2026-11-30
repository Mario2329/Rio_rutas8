package pe.riorutas.android

import android.content.Context
import android.graphics.Bitmap
import android.net.Uri
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.HttpUrl.Companion.toHttpUrlOrNull
import okhttp3.OkHttpClient
import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import retrofit2.http.Body
import retrofit2.http.POST
import retrofit2.http.Url

private data class Registro(val categoria: String, val confianza: Float, val origen: String = "android")

private interface HistorialApi {
    @POST
    suspend fun registrar(@Url url: String, @Body registro: Registro)
}

class ClasificacionRepository(context: Context) {
    private val clasificador = Clasificador(context)
    private val preferencias = context.getSharedPreferences("conexion", Context.MODE_PRIVATE)
    private val emulador = "http://10.0.2.2:8000/"
    val servidor: String get() = preferencias.getString("servidor", emulador) ?: emulador
    private val api = Retrofit.Builder()
        .baseUrl(emulador)
        .client(OkHttpClient.Builder().retryOnConnectionFailure(false).build())
        .addConverterFactory(GsonConverterFactory.create())
        .build().create(HistorialApi::class.java)

    fun cambiarServidor(valor: String): Boolean {
        val url = valor.trim().toHttpUrlOrNull() ?: return false
        if (url.encodedPath != "/" || url.query != null || url.fragment != null ||
            url.username.isNotEmpty() || url.password.isNotEmpty()) return false
        preferencias.edit().putString("servidor", url.toString()).apply()
        return true
    }

    suspend fun leerFoto(uri: Uri) = withContext(Dispatchers.IO) { clasificador.leerFoto(uri) }

    suspend fun predecir(foto: Bitmap) = withContext(Dispatchers.Default) { clasificador.predecir(foto) }

    suspend fun registrar(prediccion: Prediccion) {
        api.registrar(servidor + "api/clasificaciones/", Registro(prediccion.categoria, prediccion.confianza))
    }
}
