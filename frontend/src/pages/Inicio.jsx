import { Link } from 'react-router-dom'
import Icono from '../Icono.jsx'
import foto from '../assets/eduardo-viii.webp'

const pasos = [
  { icono: 'ruta', titulo: 'Elige tu ruta', texto: 'Selecciona el puerto de origen y uno de los destinos disponibles.' },
  { icono: 'barco', titulo: 'Describe el viaje', texto: 'Indica la embarcación, el sentido de navegación, la temporada y la distancia.' },
  { icono: 'reloj', titulo: 'Consulta la duración', texto: 'Obtén el tiempo estimado en horas y el error medio del modelo como referencia.' },
]

export default function Inicio() {
  return (
    <div className="ancho inicio">
      <section className="portada" aria-labelledby="titulo-inicio">
        <div className="introduccion">
          <p className="lugar"><span aria-hidden="true" />Amazonía peruana</p>
          <h1 id="titulo-inicio">Estima tu viaje<br />por el río.</h1>
          <p className="descripcion">Consulta cuánto puede durar un trayecto fluvial según la ruta, la embarcación y las condiciones del río.</p>
          <Link to="/estimar" className="boton boton-claro">Estimar tiempo de viaje <Icono tipo="flecha" size={19} /></Link>
          <svg className="cauces" viewBox="0 0 480 90" preserveAspectRatio="none" fill="none" aria-hidden="true">
            <path d="M-20 30C74 7 105 97 200 70S293 9 380 31s90 52 130 43M-20 43C64 22 109 108 204 81S296 20 378 42s92 51 132 44M-20 16C76-6 111 83 196 59S290-3 383 20s94 52 127 42" />
          </svg>
        </div>
        <figure className="foto">
          <img src={foto} width="1420" height="947" alt="Pasajeros a bordo del Eduardo VIII y carga en la orilla del río." fetchPriority="high" />
          <figcaption>
            <b>Eduardo VIII</b>
            <small>Iquitos — Yurimaguas</small>
          </figcaption>
        </figure>
      </section>
      <section className="guia" aria-labelledby="como-funciona">
        <div className="titulo-seccion"><h2 id="como-funciona">Cómo funciona</h2><span aria-hidden="true" /><Icono tipo="olas" /></div>
        <ol className="pasos">
          {pasos.map(({ icono, titulo, texto }) => <li key={titulo}>
            <div className="simbolo"><Icono tipo={icono} size={25} /></div>
            <div><h3>{titulo}</h3><p>{texto}</p></div>
          </li>)}
        </ol>
      </section>
    </div>
  )
}
