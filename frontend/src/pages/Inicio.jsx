import { Link } from 'react-router-dom'

export default function Inicio() {
  return (
    <section className="tarjeta">
      <h1>RíoRutas</h1>
      <p>
        Estimación del tiempo de viaje con un modelo entrenado con los viajes
        registrados por el equipo.
      </p>
      <Link to="/estimar" className="boton-enlace">
        Ir a «Estimar tiempo»
      </Link>
    </section>
  )
}
