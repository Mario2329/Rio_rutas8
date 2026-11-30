package pe.riorutas.android

import android.app.AlertDialog
import android.os.Bundle
import android.text.InputType
import android.widget.EditText
import androidx.activity.ComponentActivity
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts.PickVisualMedia
import androidx.activity.viewModels
import androidx.core.view.isVisible
import pe.riorutas.android.databinding.ActivityMainBinding
import java.text.NumberFormat
import java.util.Locale

class MainActivity : ComponentActivity() {
    private val modelo: ClasificacionViewModel by viewModels()
    private lateinit var vista: ActivityMainBinding
    private val porcentaje = NumberFormat.getPercentInstance(Locale("es", "PE")).apply {
        maximumFractionDigits = 1
    }
    private val galeria = registerForActivityResult(PickVisualMedia()) { uri ->
        uri?.let(modelo::seleccionar)
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        vista = ActivityMainBinding.inflate(layoutInflater)
        setContentView(vista.root)
        vista.seleccionar.setOnClickListener { galeria.launch(PickVisualMediaRequest(PickVisualMedia.ImageOnly)) }
        vista.reintentar.setOnClickListener { modelo.reintentar() }
        vista.conexion.setOnClickListener { configurarConexion() }
        modelo.estado.observe(this, ::mostrar)
    }

    private fun mostrar(estado: Estado) = with(vista) {
        foto.setImageBitmap(estado.foto)
        foto.isVisible = estado.foto != null
        categoria.isVisible = estado.prediccion != null
        confianza.isVisible = estado.prediccion != null
        estado.prediccion?.let {
            categoria.text = if (it.categoria == "rapido") getString(R.string.rapido)
                else it.categoria.replaceFirstChar { inicial -> inicial.uppercaseChar() }
            confianza.text = getString(R.string.confianza, porcentaje.format(it.confianza))
        }
        vista.estado.setText(estado.mensaje)
        seleccionar.isEnabled = !estado.ocupado
        conexion.isEnabled = !estado.ocupado
        reintentar.isVisible = estado.reintentar
    }

    private fun configurarConexion() {
        val campo = EditText(this).apply {
            inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_URI
            setSingleLine()
            setText(modelo.servidor)
            selectAll()
            setHint(R.string.ejemplo_url)
        }
        val dialogo = AlertDialog.Builder(this)
            .setTitle(R.string.servidor)
            .setView(campo)
            .setPositiveButton(R.string.guardar, null)
            .setNegativeButton(android.R.string.cancel, null)
            .show()
        dialogo.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener {
            if (modelo.cambiarServidor(campo.text.toString())) dialogo.dismiss()
            else campo.error = getString(R.string.url_invalida)
        }
    }
}
