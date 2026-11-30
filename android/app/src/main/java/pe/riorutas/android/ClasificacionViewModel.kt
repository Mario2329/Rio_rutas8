package pe.riorutas.android

import android.app.Application
import android.graphics.Bitmap
import android.net.Uri
import androidx.annotation.StringRes
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.LiveData
import androidx.lifecycle.MutableLiveData
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import retrofit2.HttpException

data class Estado(
    val foto: Bitmap? = null,
    val prediccion: Prediccion? = null,
    @StringRes val mensaje: Int = R.string.esperando,
    val ocupado: Boolean = false,
    val reintentar: Boolean = false
)

class ClasificacionViewModel(application: Application) : AndroidViewModel(application) {
    private val repo = ClasificacionRepository(application)
    private val actual = MutableLiveData(Estado())
    val estado: LiveData<Estado> = actual
    val servidor get() = repo.servidor
    fun cambiarServidor(valor: String) = repo.cambiarServidor(valor)

    fun seleccionar(uri: Uri) {
        if (actual.value?.ocupado == true) return
        actual.value = Estado(mensaje = R.string.clasificando, ocupado = true)
        viewModelScope.launch {
            try {
                val foto = repo.leerFoto(uri)
                actual.value = Estado(foto = foto, mensaje = R.string.clasificando, ocupado = true)
                val prediccion = repo.predecir(foto)
                guardar(Estado(foto, prediccion), prediccion)
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                actual.value = Estado(foto = actual.value?.foto, mensaje = R.string.error_foto)
            }
        }
    }

    fun reintentar() {
        val previo = actual.value ?: return
        val prediccion = previo.prediccion ?: return
        if (previo.reintentar) viewModelScope.launch { guardar(previo, prediccion) }
    }

    private suspend fun guardar(previo: Estado, prediccion: Prediccion) {
        val resultado = previo.copy(ocupado = false, reintentar = false)
        actual.value = resultado.copy(mensaje = R.string.guardando, ocupado = true)
        try {
            repo.registrar(prediccion)
            actual.value = resultado.copy(mensaje = R.string.guardado)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            val mensaje = if (e is HttpException) R.string.error_servidor else R.string.error_conexion
            actual.value = resultado.copy(mensaje = mensaje, reintentar = true)
        }
    }
}
