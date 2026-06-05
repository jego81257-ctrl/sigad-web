import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { fetchDashboardOperativo, fetchDashboard } from '../services/api'

export default function DashboardOperativoPage() {
  const [data, setData] = useState(null)
  const [kpis, setKpis] = useState(null)

  useEffect(() => {
    Promise.all([fetchDashboardOperativo(), fetchDashboard()])
      .then(([op, k]) => { setData(op); setKpis(k) })
  }, [])

  if (!data) return <div className="spinner" />

  return (
    <>
      <div className="page-header">
        <h1>Dashboard Operativo</h1>
        <p>Cola de producción, alertas y estado en planta</p>
      </div>

      <div className="grid grid-3" style={{ marginBottom: '1.5rem' }}>
        <div className="card card-metric">
          <div className="label">Equipos pendientes clonado</div>
          <div className="value">{kpis?.equipos_pendientes || 0}</div>
        </div>
        <div className="card card-metric">
          <div className="label">Técnicos activos</div>
          <div className="value">{kpis?.tecnicos_activos || 0}</div>
        </div>
        <div className="card card-metric">
          <div className="label">Alertas stock</div>
          <div className="value" style={{ color: data.alertas_stock?.length ? 'var(--warning)' : 'var(--success)' }}>
            {data.alertas_stock?.length || 0}
          </div>
        </div>
      </div>

      <div className="grid grid-2">
        <div className="card">
          <h3 style={{ marginBottom: '1rem' }}>Cola pendientes</h3>
          {data.cola_pendientes?.length ? (
            <div className="table-wrap">
              <table>
                <thead><tr><th>ID</th><th>Proyecto</th><th>Hostname</th><th>Técnico</th></tr></thead>
                <tbody>
                  {data.cola_pendientes.map(e => (
                    <tr key={e.id}>
                      <td>{e.id}</td>
                      <td><Link to={`/proyectos/${e.id_req}`}>{e.id_req}</Link></td>
                      <td>{e.hostname}</td>
                      <td>{e.tecnico}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : <div className="empty-state">Sin equipos pendientes</div>}
        </div>
        <div className="card">
          <h3 style={{ marginBottom: '1rem' }}>Alertas de inventario</h3>
          {data.alertas_stock?.length ? (
            <div className="table-wrap">
              <table>
                <thead><tr><th>Insumo</th><th>Stock</th><th>Mínimo</th></tr></thead>
                <tbody>
                  {data.alertas_stock.map(a => (
                    <tr key={a.id}>
                      <td>{a.nombre}</td>
                      <td style={{ color: 'var(--danger)' }}>{a.stock_actual}</td>
                      <td>{a.stock_minimo}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : <div className="empty-state">Stock OK</div>}
        </div>
      </div>
    </>
  )
}
