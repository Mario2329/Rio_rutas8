import { useEffect, useRef, useState } from 'react'
import Icono from '../Icono.jsx'
import { nombres, porcentaje, registrarClasificacion } from '../clasificaciones.js'

const umbralBajo = 0.60

export default function ClasificarEmbarcacion() {
  const entrada = useRef(null)
  const selector = useRef(null)
  const vistaPrevia = useRef(null)
  const [foto, setFoto] = useState(null)
  const [resultado, setResultado] = useState(null)
  const [estadoGuardado, setEstadoGuardado] = useState('')
  const [error, setError] = useState('')
  const [arrastrando, setArrastrando] = useState(false)

  useEffect(() => {
    if (!foto) return
    let vigente = true
    const imagen = vistaPrevia.current
    async function analizar() {
      try {
        await imagen.decode()
      } catch {
        if (vigente) setError('No se pudo leer la fotografía. Selecciona una imagen válida.')
        return
      }
      try {
        if (!vigente) return
        const { clasificar } = await import('../clasificador.js')
        if (!vigente) return
        const valores = await clasificar(imagen)
        if (!vigente) return
        const mejor = valores.reduce((a, b) => a.confianza >= b.confianza ? a : b)
        setResultado({ mejor, valores })
        setEstadoGuardado('Guardando en el historial…')
        try {
          await registrarClasificacion(mejor)
          if (vigente) setEstadoGuardado('Clasificación guardada en el historial.')
        } catch {
          if (vigente) setEstadoGuardado('No se pudo guardar la clasificación. Comprueba la conexión con Django.')
        }
      } catch {
        if (vigente) setError('No se pudo analizar la fotografía con el modelo local. Vuelve a seleccionarla para reintentar.')
      }
    }
    analizar()
    return () => {
      vigente = false
      URL.revokeObjectURL(foto.url)
    }
  }, [foto])

  function seleccionar(archivos) {
    if (!archivos.length) return
    const archivo = archivos[0]
    setResultado(null)
    setError('')
    const compatible = archivo.type
      ? ['image/jpeg', 'image/png', 'image/webp'].includes(archivo.type)
      : /\.(jpe?g|png|webp)$/i.test(archivo.name)
    if (archivos.length !== 1 || !compatible) {
      setFoto(null)
      setError('Selecciona una sola fotografía en formato JPG, PNG o WebP.')
      return
    }
    setFoto({ nombre: archivo.name, url: URL.createObjectURL(archivo) })
  }

  function reiniciar() {
    setFoto(null)
    setResultado(null)
    setError('')
    selector.current.focus()
  }

  const mejor = resultado?.mejor
  return (
    <div className="ancho estimador">
      <header className="encabezado">
        <h1>Clasificar embarcación</h1>
        <p>Selecciona una fotografía para identificar el tipo de embarcación.</p>
      </header>
      <div className="columnas">
        <section className="panel-formulario" aria-labelledby="titulo-foto">
          <h2 id="titulo-foto"><Icono tipo="foto" />Fotografía</h2>
          <div className={'zona-foto' + (arrastrando ? ' arrastrando' : '')}
            onDragOver={e => { e.preventDefault(); e.dataTransfer.dropEffect = 'copy'; setArrastrando(true) }}
            onDragLeave={e => { if (!e.currentTarget.contains(e.relatedTarget)) setArrastrando(false) }}
            onDrop={e => { e.preventDefault(); setArrastrando(false); seleccionar(e.dataTransfer.files) }}>
            {foto ? <figure>
              <img ref={vistaPrevia} src={foto.url} alt="Vista previa de la fotografía seleccionada" />
              <figcaption>{foto.nombre}</figcaption>
            </figure> : <><Icono tipo="foto" size={32} /><p>Arrastra tu fotografía aquí</p></>}
            <input ref={entrada} type="file" hidden accept="image/jpeg,image/png,image/webp"
              onChange={e => { seleccionar(e.target.files); e.target.value = '' }} />
            <button ref={selector} type="button" className="boton" onClick={() => entrada.current.click()}>
              {foto ? 'Cambiar fotografía' : 'Seleccionar fotografía'}
            </button>
            <small>JPG, PNG o WebP</small>
          </div>
        </section>
        <section className="panel-resultado" aria-labelledby="titulo-clase">
          <div className="resultado-titulo"><Icono tipo="barco" /><h2 id="titulo-clase">Resultado de la clasificación</h2></div>
          <div className="lectura" aria-live="polite" aria-atomic="true">
            {error ? <p className="error-foto">{error}</p> : mejor ? <>
              <p className="etiqueta">Categoría predicha</p>
              <p className="clase-predicha">{nombres[mejor.clase]}</p>
              <h3 className="titulo-confianza">Confianza por categoría</h3>
              <ul className="confianzas">
                {resultado.valores.map(({ clase, confianza }) => <li key={clase}>
                  <span>{nombres[clase]}</span><strong>{porcentaje.format(confianza)}</strong>
                  <meter min="0" max="1" value={confianza} aria-label={'Confianza en ' + nombres[clase]} />
                </li>)}
              </ul>
              {mejor.confianza < umbralBajo && <p className="confianza-baja"><Icono tipo="info" size={19} />
                Confianza baja. Prueba con una foto más cercana donde se vea la embarcación completa.</p>}
              <p className="estado-guardado">{estadoGuardado}</p>
            </> : <div className="espera"><span className="simbolo"><Icono tipo={foto ? 'reloj' : 'barco'} size={30} /></span>
              <h3>{foto ? 'Analizando fotografía…' : 'Aún no hay una clasificación'}</h3>
              <p>{foto ? 'El modelo se está ejecutando en tu dispositivo.' : 'Aquí verás la categoría predicha y la confianza de cada opción.'}</p>
            </div>}
          </div>
          {(mejor || error) && <div className="accion-clasificador"><button type="button" className="boton" onClick={reiniciar}>Analizar otra fotografía</button></div>}
          <p className="nota"><Icono tipo="info" size={17} />La fotografía se analiza en tu navegador y permanece en tu dispositivo.</p>
        </section>
      </div>
    </div>
  )
}
