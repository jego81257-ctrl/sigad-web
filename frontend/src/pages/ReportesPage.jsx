import { useEffect, useState } from 'react'
import {
  fetchRendimientoTecnicos, fetchEquiposPorMes, fetchErroresRetrabajos,
  fetchInventarioEstado, fetchProyectosRiesgo, exportReporte, fetchDashboard,
} from '../services/api'

const REPORTES = [
  { id: 'tecnicos', title: 'Productividad por Técnico', fetch: fetchRendimientoTecnicos },
  { id: 'mes', title: 'Equipos por Mes', fetch: fetchEquiposPorMes },
  { id: 'retrabajos', title: 'Errores y Retrabajos', fetch: fetchErroresRetrabajos },
  { id: 'inventario', title: 'Estado Inventario Equipos', fetch: fetchInventarioEstado },
  { id: 'riesgo', title: 'Proyectos en Riesgo', fetch: fetchProyectosRiesgo },
  { id: 'sla', title: 'Cumplimiento SLA', fetch: () => fetchDashboard().then(k => [{ cumplimiento_sla: k.cumplimiento_sla, proyectos_en_riesgo: k.proyectos_en_riesgo, tasa_retrabajo: k.tasa_retrabajo }]) },
  { id: 'qc', title: 'Tasa QC', fetch: () => fetchDashboard().then(k => [{ tasa_qc: k.tasa_qc_aprobados, equipos_fallidos: k.equipos_fallidos }]) },
  { id: 'productividad', title: 'Equipos Mes Actual', fetch: () => fetchDashboard().then(k => [{ equipos_mes: k.equipos_mes_actual, total: k.total_equipos }]) },
]

export default function ReportesPage() {
  const [active, setActive] = useState('tecnicos')
  const [data, setData] = useState([])

  useEffect(() => {
    const r = REPORTES.find(x => x.id === active)
    if (r) r.fetch().then(setData)
  }, [active])

  const download = async (tipo) => {
    try {
      const blob = await exportReporte(tipo)
      const a = document.createElement('a')
      a.href = URL.createObjectURL(blob)
      a.download = `reporte_${tipo}.xlsx`
      a.click()
    } catch { alert('Exportación no disponible para este reporte') }
  }

  const keys = data[0] ? Object.keys(data[0]) : []

  return (
    <>
      <div className="page-header"><h1>Reportes y Analítica</h1><p>8 reportes exportables con métricas operativas</p></div>
      <div style={{ display: 'flex', gap: '.5rem', flexWrap: 'wrap', marginBottom: '1.5rem' }}>
        {REPORTES.map(r => (
          <button key={r.id} className={`btn btn-sm ${active === r.id ? 'btn-primary' : 'btn-secondary'}`} onClick={() => setActive(r.id)}>{r.title}</button>
        ))}
      </div>
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1rem' }}>
          <h3>{REPORTES.find(r => r.id === active)?.title}</h3>
          <button className="btn btn-secondary btn-sm" onClick={() => download(active)}>Exportar Excel</button>
        </div>
        {data.length ? (
          <div className="table-wrap">
            <table>
              <thead><tr>{keys.map(k => <th key={k}>{k.replace(/_/g, ' ')}</th>)}</tr></thead>
              <tbody>{data.map((row, i) => <tr key={i}>{keys.map(k => <td key={k}>{String(row[k] ?? '—')}</td>)}</tr>)}</tbody>
            </table>
          </div>
        ) : <div className="empty-state">Sin datos</div>}
      </div>
    </>
  )
}
