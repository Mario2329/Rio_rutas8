import * as tf from '@tensorflow/tfjs'
import exportacion from '@modelo-t08/model.json'
import metadata from '@modelo-t08/metadata.json'
import urlPesos from '@modelo-t08/weights.bin?url'

let carga

async function cargarModelo() {
  await tf.setBackend('cpu')
  const respuesta = await fetch(urlPesos)
  if (!respuesta.ok) throw new Error('No se pudieron cargar los pesos del modelo.')
  return tf.loadLayersModel(tf.io.fromMemory({
    modelTopology: exportacion.modelTopology,
    weightSpecs: exportacion.weightsManifest[0].weights,
    weightData: await respuesta.arrayBuffer(),
  }))
}

export async function clasificar(imagen) {
  carga ??= cargarModelo().catch(error => {
    carga = undefined
    throw error
  })
  const modelo = await carga
  // Mismo recorte central y divisor que @teachablemachine/image en la evaluación.
  const lado = metadata.imageSize
  const escala = lado / Math.min(imagen.naturalWidth, imagen.naturalHeight)
  const ancho = Math.ceil(imagen.naturalWidth * escala)
  const alto = Math.ceil(imagen.naturalHeight * escala)
  const lienzo = document.createElement('canvas')
  lienzo.width = lienzo.height = lado
  const contexto = lienzo.getContext('2d', { willReadFrequently: true })
  contexto.drawImage(imagen,
    -Math.floor((ancho - lado) / 2), -Math.floor((alto - lado) / 2), ancho, alto)

  const valores = tf.tidy(() => {
    const entrada = tf.browser.fromPixels(lienzo, 3).toFloat().div(127).sub(1).expandDims(0)
    return modelo.predict(entrada).dataSync()
  })
  if (valores.length !== metadata.labels.length || !valores.every(Number.isFinite)) {
    throw new Error('El modelo devolvió un resultado inválido.')
  }
  return metadata.labels.map((clase, i) => ({ clase, confianza: valores[i] }))
}
