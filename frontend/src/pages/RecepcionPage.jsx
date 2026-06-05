import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { fetchRequerimientos } from '../services/api'

const ESTADOS = ['Todos', 'En Proceso', 'QC Pendiente', 'Listo Despacho', 'Despachado', 'Cancelado']

export default function RecepcionPage() {
  const [data, setData] = useState({ items: [] })
  const [filtro, setFiltro] = useState('Todos')
  const [loading, setLoading] = useState(false)

  const load = async () => {
    setLoading(true)
    const params = filtro !== 'Todos' ? { estado: filtro } : {}
    const result = await fetchRequerimientos(params)
    setData(result)
    setLoading(false)
  }

  useEffect(() => { load() }, [filtro])

  return (
    <>
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <h1>Recepción</h1>
          <p>Panel inicial de recepción para iniciar el flujo de ingreso y trazabilidad de equipos.</p>
        </div>
        <Link to="/proyectos" className="btn btn-secondary btn-sm">Volver a Proyectos</Link>
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '.75rem', marginBottom: '1rem' }}>
        <select className="form-select" style={{ maxWidth: 240 }} value={filtro} onChange={e => setFiltro(e.target.value)}>
          {ESTADOS.map(estado => <option key={estado} value={estado}>{estado}</option>)}
        </select>
        <span style={{ color: 'var(--text-muted)' }}>Filtrar por estado de proyecto para distinguir recepciones pendientes.</span>
      </div>

      <div className="card">
        {loading ? (
          <div className="spinner" />
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Código</th><th>Cliente</th><th>Cantidad</th><th>Recibidos</th><th>Avance</th><th>Estado</th><th>Fecha límite</th><th>Acciones</th>
                </tr>
              </thead>
              <tbody>
                {data.items.map(item => (
                  <tr key={item.id_req}>
                    <td><Link to={`/recepcion/${item.id_req}`}>{item.id_req}</Link></td>
                    <td>{item.cliente}</td>
                    <td>{item.cantidad}</td>
                    <td>{item.equipos_count}/{item.cantidad}</td>
                    <td>
                      <div className="progress-bar" style={{ width: 120 }}>
                        <div className="progress-fill" style={{ width: `${item.avance_pct || 0}%` }} />
                      </div>
                      <small>{item.avance_pct || 0}%</small>
                    </td>
                    <td><span className="badge badge-blue">{item.estado}</span></td>
                    <td>{item.fecha_limite}</td>
                    <td><Link to={`/recepcion/${item.id_req}`} className="btn btn-secondary btn-sm">Abrir</Link></td>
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
