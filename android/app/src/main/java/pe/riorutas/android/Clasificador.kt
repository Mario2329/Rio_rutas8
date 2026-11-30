package pe.riorutas.android

import android.content.Context
import android.graphics.Bitmap
import android.graphics.ColorSpace
import android.graphics.ImageDecoder
import android.net.Uri
import org.tensorflow.lite.Interpreter
import java.io.FileInputStream
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.nio.channels.FileChannel

data class Prediccion(val categoria: String, val confianza: Float)

class Clasificador(private val context: Context) {
    private val modelo by lazy {
        context.assets.openFd("model_unquant.tflite").use { asset ->
            FileInputStream(asset.fileDescriptor).channel.use { canal ->
                canal.map(FileChannel.MapMode.READ_ONLY, asset.startOffset, asset.declaredLength)
            }
        }
    }
    private val etiquetas by lazy {
        context.assets.open("labels.txt").bufferedReader().useLines { lineas ->
            lineas.filter { it.isNotBlank() }.map { it.trim().substringAfter(' ') }.toList()
        }
    }

    fun leerFoto(uri: Uri): Bitmap {
        val fuente = ImageDecoder.createSource(context.contentResolver, uri)
        return ImageDecoder.decodeBitmap(fuente) { decoder, info, _ ->
            val escala = minOf(1f, 1280f / maxOf(info.size.width, info.size.height))
            decoder.setTargetSize(
                (info.size.width * escala).toInt().coerceAtLeast(1),
                (info.size.height * escala).toInt().coerceAtLeast(1)
            )
            decoder.allocator = ImageDecoder.ALLOCATOR_SOFTWARE
            decoder.setTargetColorSpace(ColorSpace.get(ColorSpace.Named.SRGB))
        }
    }

    fun predecir(foto: Bitmap): Prediccion = Interpreter(modelo).use { interprete ->
        val forma = interprete.getInputTensor(0).shape()
        val lado = minOf(foto.width, foto.height)
        val cuadrado = Bitmap.createBitmap(foto, (foto.width - lado) / 2, (foto.height - lado) / 2, lado, lado)
        val muestra = Bitmap.createScaledBitmap(cuadrado, forma[2], forma[1], true)
        val pixeles = IntArray(muestra.width * muestra.height)
        muestra.getPixels(pixeles, 0, muestra.width, 0, 0, muestra.width, muestra.height)
        val entrada = ByteBuffer.allocateDirect(interprete.getInputTensor(0).numBytes()).order(ByteOrder.nativeOrder())
        // Mismo recorte central y normalización RGB que el clasificador web de RíoRutas.
        val canalesRgb = intArrayOf(16, 8, 0)
        for (pixel in pixeles) {
            for (bits in canalesRgb) {
                entrada.putFloat(((pixel shr bits) and 255) / 127f - 1f)
            }
        }
        entrada.rewind()
        val salida = arrayOf(FloatArray(etiquetas.size))
        interprete.run(entrada, salida)
        val resultados = salida.single()
        require(resultados.all { it.isFinite() && it in 0f..1f })
        val mejor = resultados.indices.maxBy { resultados[it] }
        Prediccion(etiquetas[mejor], resultados[mejor])
    }
}
