import { NavLink, Route, Routes } from 'react-router-dom'
import EstimarTiempo from './pages/EstimarTiempo.jsx'
import Inicio from './pages/Inicio.jsx'
import ClasificarEmbarcacion from './pages/ClasificarEmbarcacion.jsx'
import Historial from './pages/Historial.jsx'
import Icono from './Icono.jsx'

const paginas = [
  { ruta: '/', titulo: 'Inicio', pagina: <Inicio /> },
  { ruta: '/estimar', titulo: 'Estimar tiempo', pagina: <EstimarTiempo /> },
  { ruta: '/clasificar', titulo: 'Clasificar embarcación', pagina: <ClasificarEmbarcacion /> },
  { ruta: '/historial', titulo: 'Historial', pagina: <Historial /> },
]

export default function App() {
  return (
    <>
      <a className="salto" href="#contenido">Ir al contenido</a>
      <header className="cabecera">
        <div className="ancho barra">
          <NavLink to="/" className="marca" aria-label="RíoRutas, inicio">
            <span className="insignia"><Icono tipo="barco" size={30} /></span>RíoRutas
          </NavLink>
          <nav aria-label="Navegación principal">
            {paginas.map(({ ruta, titulo }) => <NavLink to={ruta} key={ruta} end>{titulo}</NavLink>)}
          </nav>
        </div>
      </header>
      <main id="contenido" tabIndex="-1">
        <Routes>
          {paginas.map(({ ruta, pagina }) => <Route path={ruta} element={pagina} key={ruta} />)}
        </Routes>
      </main>
      <footer><div className="ancho pie">
        <span className="firma"><Icono tipo="barco" /> RíoRutas</span>
        <div className="pie-datos">
          <span>Transporte fluvial · Amazonía peruana</span>
          <details className="creditos">
            <summary>Créditos fotográficos</summary>
            <p>Eduardo VIII · Fotografía de <a href="https://commons.wikimedia.org/wiki/File:Cargo-Passenger-Ship_Eduardo_VIII.jpg">Maurice Chédel</a> · <a href="https://creativecommons.org/licenses/by/3.0/">CC BY 3.0</a> · Foto adaptada al encuadre</p>
          </details>
        </div>
      </div></footer>
    </>
  )
}
