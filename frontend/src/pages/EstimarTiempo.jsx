import React, { useEffect, useState } from "react";

import Icono from "../Icono.jsx";

const API = (import.meta.env.VITE_ML_URL || "http://127.0.0.1:8000").replace(/\/$/, "");
const formato = new Intl.NumberFormat("es-PE", { maximumFractionDigits: 2 });
const tipos = { lancha: "Lancha", rapido: "Rápido", ferry: "Ferry" };
const nombre = (valor) => valor.replace(/(^|\s)\S/g, (letra) => letra.toLocaleUpperCase("es-PE"));

function mensajeError(datos) {
  if (typeof datos.detail === "string") return datos.detail;
  return Object.entries(datos).map(([campo, mensaje]) =>
    `${campo.replaceAll("_", " ")}: ${[].concat(mensaje).join(" ")}`
  ).join(". ");
}

export default function EstimarTiempo() {
  const [combinaciones, guardarCombinaciones] = useState([]);
  const [origen, guardarOrigen] = useState("");
  const [destino, guardarDestino] = useState("");
  const [resultado, guardarResultado] = useState(null);
  const [error, guardarError] = useState("");
  const [cargando, guardarCargando] = useState(false);

  const [intento, guardarIntento] = useState(0);

  useEffect(() => {
    const controlador = new AbortController();
    async function cargarRutas() {
      try {
        const respuesta = await fetch(`${API}/api/modelo/`, { signal: controlador.signal });
        if (!respuesta.ok) throw new Error();
        const meta = await respuesta.json();
        if (!meta.combinaciones_entrenamiento?.length) throw new Error();
        guardarCombinaciones(meta.combinaciones_entrenamiento);
      } catch {
        if (!controlador.signal.aborted) guardarError("No se pudieron cargar las rutas del modelo. Comprueba la conexión con el servicio e inténtalo de nuevo.");
      }
    }
    cargarRutas();
    return () => controlador.abort();
  }, [intento]);

  const origenes = [...new Set(combinaciones.map((ruta) => ruta.origen))];
  const origenActivo = origen || origenes[0] || "";
  const rutas = combinaciones.filter((ruta) => ruta.origen === origenActivo);
  const destinos = [...new Set(rutas.map((ruta) => ruta.destino))];
  const destinoActivo = destino || destinos[0] || "";
  const embarcaciones = rutas.filter((ruta) => ruta.destino === destinoActivo);

  async function enviar(evento) {
    evento.preventDefault();
    const datos = Object.fromEntries(new FormData(evento.currentTarget));
    datos.distancia_km = Number(datos.distancia_km);
    guardarResultado(null);
    guardarError("");
    guardarCargando(true);
    try {
      const respuesta = await fetch(`${API}/api/predecir/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(datos),
      });
      const contenido = await respuesta.json().catch(() => null);
      if (!respuesta.ok || !contenido) {
        throw new Error(contenido ? mensajeError(contenido) : `Respuesta no disponible (HTTP ${respuesta.status}).`);
      }
      guardarResultado({ ...contenido, viaje: datos });
    } catch (fallo) {
      guardarError(fallo instanceof TypeError ? "No se pudo conectar con el servicio de estimación." : fallo.message);
    } finally {
      guardarCargando(false);
    }
  }

  const viaje = resultado?.viaje;
  const cargandoRutas = !combinaciones.length && !error;

  return (
    <div className="ancho estimador">
      <header className="encabezado">
        <p className="lugar"><span aria-hidden="true" />Planificación fluvial</p>
        <h1>Estimar tiempo de viaje</h1>
        <p>Selecciona tu trayecto y las condiciones de navegación.</p>
      </header>
      <div className="columnas">
        <form className="panel-formulario" onSubmit={enviar} onChange={() => {
          guardarResultado(null);
          guardarError("");
        }} aria-labelledby="titulo-formulario">
          <h2 id="titulo-formulario"><Icono tipo="ajustes" />Datos del viaje</h2>
          <fieldset disabled={cargando || !combinaciones.length}>
            <legend className="solo-lector">Ruta y condiciones del viaje</legend>
            <div className="campos">
              <label>Origen<select name="origen" value={origenActivo} onChange={(evento) => {
                guardarOrigen(evento.target.value);
                guardarDestino("");
              }}>
                {origenes.map((valor) => <option key={valor} value={valor}>{nombre(valor)}</option>)}
              </select></label>
              <label>Destino<select name="destino" value={destinoActivo} onChange={(evento) => guardarDestino(evento.target.value)}>
                {destinos.map((valor) => <option key={valor} value={valor}>{nombre(valor)}</option>)}
              </select></label>
              <label>Embarcación<select name="tipo_embarcacion">
                {embarcaciones.map(({ tipo_embarcacion: tipo }) => <option key={tipo} value={tipo}>{tipos[tipo]}</option>)}
              </select></label>
              <label>Sentido<select name="sentido">
                <option value="bajada">Bajada (río abajo)</option><option value="surcada">Surcada (río arriba)</option>
              </select></label>
              <label>Temporada<select name="temporada">
                <option value="creciente">Creciente</option><option value="vaciante">Vaciante</option>
              </select></label>
              <label>Distancia (km)<input type="number" name="distancia_km" min={1} max={3000} step="any" required placeholder="Ej. 200" /></label>
            </div>
            <button className="boton" type="submit">{cargandoRutas ? "Cargando rutas…" : cargando ? "Estimando…" : "Estimar duración"}<Icono tipo="flecha" size={18} /></button>
          </fieldset>
        </form>
        <section className="panel-resultado" aria-labelledby="titulo-resultado">
          <div className="resultado-titulo"><Icono tipo="reloj" /><h2 id="titulo-resultado">Estimación del viaje</h2></div>
          <div className="lectura" role="status" aria-live="polite" aria-atomic="true">
            {resultado ? <>
              <p className="etiqueta">Duración estimada</p>
              <p className="duracion">{formato.format(resultado.horas_estimadas)} <span>h</span></p>
              <p className="margen">± {formato.format(resultado.mae_horas)} h de error medio (MAE)</p>
              <dl className="resumen">
                <div><dt>Ruta</dt><dd>{nombre(viaje.origen)} → {nombre(viaje.destino)}</dd></div>
                <div><dt>Embarcación</dt><dd>{tipos[viaje.tipo_embarcacion]}</dd></div>
                <div><dt>Navegación</dt><dd>{nombre(viaje.sentido)} · {nombre(viaje.temporada)}</dd></div>
                <div><dt>Distancia</dt><dd>{formato.format(viaje.distancia_km)} km</dd></div>
                <div><dt>Modelo</dt><dd>Versión {resultado.version_modelo}</dd></div>
              </dl>
            </> : !error && <div className="espera">
              <span className="simbolo"><Icono tipo={cargando ? "reloj" : "ruta"} size={30} /></span>
              <h3>{cargandoRutas ? "Cargando rutas…" : cargando ? "Calculando la duración…" : "Aún no hay una estimación"}</h3>
              <p>{cargandoRutas ? "Consultando los trayectos disponibles." : cargando ? "Consultando el modelo con los datos del viaje." : "Completa los datos del viaje para ver el tiempo estimado y su margen de error."}</p>
            </div>}
          </div>
          {error && <div className="aviso-error" role="alert">
            <h3><Icono tipo="info" />Servicio de estimación</h3><p>{error}</p>
            {!combinaciones.length && <button type="button" className="boton" onClick={() => {
              guardarError("");
              guardarIntento(intento + 1);
            }}>Volver a cargar rutas</button>}
          </div>}
          <p className="nota"><Icono tipo="info" size={17} />Modelo entrenado con datos sintéticos a partir de 12 salidas de referencia.</p>
        </section>
      </div>
    </div>
  );
}
