const api = (import.meta.env.VITE_ML_URL || 'http://127.0.0.1:8000').replace(/\/$/, '')
const url = `${api}/api/clasificaciones/`

export const nombres = { lancha: 'Lancha', rapido: 'Rápido', ferry: 'Ferry', otro: 'Otro' }
export const porcentaje = new Intl.NumberFormat('es-PE', { style: 'percent', maximumFractionDigits: 1 })

export async function registrarClasificacion({ clase, confianza }) {
  const respuesta = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ categoria: clase, confianza, origen: 'web' }),
  })
  if (!respuesta.ok) throw new Error('No se pudo guardar la clasificación en el historial.')
}

export async function consultarClasificaciones(signal) {
  const respuesta = await fetch(url, { signal })
  if (!respuesta.ok) throw new Error('No se pudo cargar el historial.')
  return respuesta.json()
}
