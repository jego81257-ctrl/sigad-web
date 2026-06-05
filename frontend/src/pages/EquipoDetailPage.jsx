import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { fetchHistorialEquipo, buscarEquipos } from '../services/api'

export default function EquipoDetailPage() {
  const { id } = useParams()
  const [historial, setHistorial] = useState([])
  const [search, setSearch] = useState('')
  const [results, setResults] = useState([])

  useEffect(() => {
    if (id) fetchHistorialEquipo(id).then(setHistorial).catch(() => {})
  }, [id])

  const handleSearch = async (e) => {
    e.preventDefault()
    if (search.length >= 2) setResults(await buscarEquipos(search))
  }

  if (!id) {
    return (
      <>
        <div className="page-header"><h1>Buscar Equipos</h1><p>Búsqueda por serie, hostname, MAC o asset tag</p></div>
        <div className="card">
          <form onSubmit={handleSearch} style={{ display: 'flex', gap: '.75rem', marginBottom: '1rem' }}>
            <input className="form-input" placeholder="Buscar..." value={search} onChange={e => setSearch(e.target.value)} />
            <button className="btn btn-primary">Buscar</button>
          </form>
          {results.length > 0 && (
            <div className="table-wrap">
              <table>
                <thead><tr><th>ID</th><th>Proyecto</th><th>Serie</th><th>Hostname</th><th>Estado</th><th></th></tr></thead>
                <tbody>
                  {results.map(e => (
                    <tr key={e.id}>
                      <td>{e.id}</td><td>{e.id_req}</td><td>{e.num_serie}</td><td>{e.hostname}</td>
                      <td>{e.estado_general}</td>
                      <td><Link to={`/equipos/${e.id}`} className="btn btn-secondary btn-sm">Ver</Link></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </>
    )
  }

  return (
    <>
      <div className="page-header">
        <Link to="/equipos" style={{ fontSize: '.875rem' }}>← Buscar equipos</Link>
        <h1>Equipo #{id}</h1>
        <p>Trazabilidad completa</p>
      </div>
      <div className="card">
        <h3 style={{ marginBottom: '1rem' }}>Timeline de eventos</h3>
        {historial.length ? (
          <div className="timeline">
            {historial.map(h => (
              <div key={h.id} className="timeline-item">
                <div className="event">{h.evento}</div>
                <div className="meta">{h.usuario} — {new Date(h.fecha).toLocaleString()} {h.detalle && `— ${h.detalle}`}</div>
              </div>
            ))}
          </div>
        ) : <div className="empty-state">Sin eventos registrados</div>}
      </div>
    </>
  )
}
