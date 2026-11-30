const trazos = {
  foto: <><rect x="3" y="4" width="18" height="16" rx="2" /><circle cx="8" cy="9" r="1.5" /><path d="m4 18 5-5 3 3 4-6 5 7" /></>,
  barco: <><path d="M3 15h18l-4 4H7l-4-4Zm3 0 1-6h9l2.5 6M9 9V6h5v3M9 12h1m3 0h1M2 21c2 1 3 1 5 0 2 1 3 1 5 0 2 1 3 1 5 0 2 1 3 1 5 0" /></>,
  ruta: <><circle cx="5" cy="18" r="2.5" /><circle cx="19" cy="6" r="2.5" /><path d="M7.5 18H15a3 3 0 0 0 0-6H9a3 3 0 0 1 0-6h7.5" /></>,
  reloj: <><circle cx="12" cy="12" r="8.5" /><path d="M12 7v5l3 2" /></>,
  ajustes: <><path d="M3 6h4m4 0h10M3 12h11m4 0h3M3 18h2m4 0h12" /><circle cx="9" cy="6" r="2" /><circle cx="16" cy="12" r="2" /><circle cx="7" cy="18" r="2" /></>,
  flecha: <path d="M4 12h15m-6-6 6 6-6 6" />,
  pin: <><path d="M19 10c0 5-7 11-7 11S5 15 5 10a7 7 0 0 1 14 0Z" /><circle cx="12" cy="10" r="2.2" /></>,
  info: <><circle cx="12" cy="12" r="9" /><path d="M12 11v6m0-10v.1" /></>,
  olas: <path d="M2 7c4-4 6 4 10 0s6 4 10 0M2 12c4-4 6 4 10 0s6 4 10 0M2 17c4-4 6 4 10 0s6 4 10 0" />,
}

export default function Icono({ tipo, size = 22 }) {
  return <svg aria-hidden="true" width={size} height={size} viewBox="0 0 24 24"
    fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round">
    {trazos[tipo]}
  </svg>
}
