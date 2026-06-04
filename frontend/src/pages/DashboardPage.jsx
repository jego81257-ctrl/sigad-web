import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  fetchDashboard, fetchRendimientoTecnicos, fetchProyectosRiesgo,
  fetchEquiposPorMes, exportReporte,
} from '../services/api'

function MetricCard({ label, value, sub, alert }) {
  return (
    <div className="card card-metric">
      <div className="label">{label}</div>
      <div className="value">{value}</div>
      {sub && <div className="sub">{sub}</div>}
      {alert && <span className={`badge badge-${alert}`} style={{ marginTop: '.5rem' }}>{alert === 'red' ? 'Riesgo' : alert === 'yellow' ? 'Atención' : 'OK'}</span>}
    </div>
  )
}

function BarChart({ data, labelKey = 'mes', valueKey = 'total' }) {
  if (!data?.length) return <div className="empty-state">Sin datos</div>
  const max = Math.max(...data.map(d => d[valueKey] || 0), 1)
  return (
    <div className="chart-bar">
      {data.map((d, i) => (
        <div key={i} className="chart-bar-item">
          <div className="chart-bar-fill" style={{ height: `${((d[valueKey] || 0) / max) * 100}%` }} />
          <span className="chart-bar-label">{d[labelKey]}</span>
        </div>
      ))}
    </div>
  )
}

export default function DashboardPage() {
  const [kpis, setKpis] = useState(null)
  const [tecnicos, setTecnicos] = useState([])
  const [riesgo, setRiesgo] = useState([])
  const [mesData, setMesData] = useState([])
  const [error, setError] = useState('')

  useEffect(() => {
    Promise.all([
      fetchDashboard(),
      fetchRendimientoTecnicos(),
      fetchProyectosRiesgo(),
      fetchEquiposPorMes(),
    ]).then(([k, t, r, m]) => {
      setKpis(k)
      setTecnicos(t)
      setRiesgo(r)
      setMesData(m.map(d => ({ ...d, mes: `${d.mes}/${d.anio}` })))
    }).catch(e => setError(e.message))
  }, [])

  if (error) return <div className="alert alert-error">{error}</div>
  if (!kpis) return <div className="spinner" />

  return (
    <>
      <div className="page-header">
        <h1>Dashboard Ejecutivo</h1>
        <p>KPIs, SLA, productividad y proyectos en riesgo</p>
      </div>

      <div className="grid grid-4" style={{ marginBottom: '1.5rem' }}>
        <MetricCard label="Proyectos activos" value={kpis.reqs_activos} sub={`${kpis.total_requerimientos} total`} />
        <MetricCard label="Equipos procesados" value={kpis.total_equipos} sub={`${kpis.equipos_mes_actual} este mes`} />
        <MetricCard label="Cumplimiento SLA" value={`${kpis.cumplimiento_sla}%`} alert={kpis.cumplimiento_sla >= 90 ? 'green' : 'yellow'} />
        <MetricCard label="Proyectos en riesgo" value={kpis.proyectos_en_riesgo} alert={kpis.proyectos_en_riesgo > 0 ? 'red' : 'green'} />
        <MetricCard label="Tasa QC aprobados" value={`${kpis.tasa_qc_aprobados}%`} />
        <MetricCard label="Retrabajos" value={`${kpis.tasa_retrabajo}%`} alert={kpis.tasa_retrabajo > 5 ? 'red' : 'green'} />
        <MetricCard label="Clonados OK" value={kpis.equipos_clonados_ok} sub={`${kpis.equipos_pendientes} pendientes`} />
        <MetricCard label="Tiempo medio despacho" value={kpis.tiempo_medio_despacho || 'N/D'} />
      </div>

      <div className="grid grid-2">
        <div className="card">
          <h3 style={{ marginBottom: '1rem', fontSize: '1rem' }}>Equipos por mes</h3>
          <BarChart data={mesData} />
        </div>
        <div className="card">
          <h3 style={{ marginBottom: '1rem', fontSize: '1rem' }}>Productividad por técnico</h3>
          <BarChart data={tecnicos.map(t => ({ mes: t.tecnico?.slice(0, 8), total: t.total }))} />
        </div>
      </div>

      {riesgo.length > 0 && (
        <div className="card" style={{ marginTop: '1.5rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
            <h3 style={{ fontSize: '1rem' }}>Proyectos en riesgo SLA</h3>
            <button className="btn btn-secondary btn-sm" onClick={() => exportReporte('riesgo').then(b => {
              const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = 'riesgo.xlsx'; a.click()
            })}>Exportar Excel</button>
          </div>
          <div className="table-wrap">
            <table>
              <thead><tr><th>Proyecto</th><th>Cliente</th><th>Avance</th><th>Días rest.</th><th>Alerta</th></tr></thead>
              <tbody>
                {riesgo.map(r => (
                  <tr key={r.id_req}>
                    <td><Link to={`/proyectos/${r.id_req}`}>{r.id_req}</Link></td>
                    <td>{r.cliente}</td>
                    <td>{r.avance_pct}%</td>
                    <td>{r.dias_restantes}</td>
                    <td><span className={`badge badge-${r.nivel === 'rojo' ? 'red' : r.nivel === 'amarillo' ? 'yellow' : 'green'}`}>{r.nivel}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </>
  )
}
