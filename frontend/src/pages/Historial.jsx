import { useEffect, useState } from 'react'
import { consultarClasificaciones, nombres, porcentaje } from '../clasificaciones.js'

const fecha = new Intl.DateTimeFormat('es-PE', { dateStyle: 'short', timeZone: 'America/Lima' })
const hora = new Intl.DateTimeFormat('es-PE', { timeStyle: 'medium', timeZone: 'America/Lima' })

export default function Historial() {
  const [registros, setRegistros] = useState(null)
  const [error, setError] = useState(false)

  useEffect(() => {
    const controlador = new AbortController()
    let consultando = false

    async function actualizar() {
      if (consultando || controlador.signal.aborted) return
      consultando = true
      try {
        const filas = await consultarClasificaciones(controlador.signal)
        if (controlador.signal.aborted) return
        // La API ya ordena por fecha e ID descendentes.
        const unicos = new Map(filas.map(fila => [fila.id, fila]))
        setRegistros([...unicos.values()])
        setError(false)
      } catch {
        if (!controlador.signal.aborted) setError(true)
      } finally {
        consultando = false
      }
    }

    actualizar()
    const intervalo = window.setInterval(actualizar, 2000)
    return () => {
      window.clearInterval(intervalo)
      controlador.abort()
    }
  }, [])

  return (
    <div className="ancho estimador">
      <header className="encabezado">
        <h1>Historial de clasificaciones</h1>
        <small style={{ color: 'var(--verde)' }}><span aria-hidden="true">● </span>Actualización automática</small>
      </header>
      <div className="historial">
        {registros?.length ? <table>
          <caption className="solo-lector">Clasificaciones de embarcaciones, de más reciente a más antigua</caption>
          <thead><tr>
            <th scope="col">Categoría predicha</th><th scope="col">Confianza</th>
            <th scope="col">Fecha</th><th scope="col">Hora (Lima)</th><th scope="col">Origen</th>
          </tr></thead>
          <tbody>{registros.map(({ id, categoria, confianza, fecha_hora, origen }) => {
            const instante = new Date(fecha_hora)
            return <tr key={id}>
              <td>{nombres[categoria]}</td><td>{porcentaje.format(confianza)}</td>
              <td>{fecha.format(instante)}</td><td>{hora.format(instante)}</td>
              <td>{origen === 'android' ? 'Android' : 'Web'}</td>
            </tr>
          })}</tbody>
        </table> : <p role="status">{error ? 'No se pudo cargar el historial. Comprueba la conexión con Django.'
          : registros ? 'Aún no hay clasificaciones registradas.' : 'Cargando historial…'}</p>}
      </div>
    </div>
  )
}
