import { NavLink, Route, Routes } from 'react-router-dom'
import EstimarTiempo from './pages/EstimarTiempo.jsx'
import Inicio from './pages/Inicio.jsx'

export default function App() {
  return (
    <>
      <header className="barra">
        <NavLink to="/" className="marca">
          RíoRutas
        </NavLink>
        <nav>
          <NavLink to="/" end>
            Inicio
          </NavLink>
          <NavLink to="/estimar">Estimar tiempo</NavLink>
        </nav>
      </header>

      <main className="contenido">
        <Routes>
          <Route path="/" element={<Inicio />} />
          <Route path="/estimar" element={<EstimarTiempo />} />
        </Routes>
      </main>
    </>
  )
}
