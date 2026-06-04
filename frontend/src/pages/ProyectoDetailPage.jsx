import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import {
  fetchRequerimiento, fetchEquiposLote, updateEquipo, bulkUpdateEquipos,
  exportLoteExcel, fetchConfigProyecto, fetchActas,
} from '../services/api'

export default function ProyectoDetailPage() {
  const { id } = useParams()
  const [proyecto, setProyecto] = useState(null)
  const [equipos, setEquipos] = useState([])
  const [selected, setSelected] = useState([])
  const [tab, setTab] = useState('equipos')

  const load = () => {
    fetchRequerimiento(id).then(setProyecto)
    fetchEquiposLote(id).then(setEquipos)
  }
  useEffect(() => { load() }, [id])

  const handleBulk = async (field, value) => {
    if (!selected.length) return
    await bulkUpdateEquipos({ ids: selected, [field]: value })
    setSelected([])
    load()
  }

  const handleExport = async () => {
    const blob = await exportLoteExcel(id)
    const a = document.createElement('a')
    a.href = URL.createObjectURL(blob)
    a.download = `Trazabilidad_${id}.xlsx`
    a.click()
  }

  if (!proyecto) return <div className="spinner" />

  return (
    <>
      <div className="page-header">
        <Link to="/proyectos" style={{ fontSize: '.875rem', color: 'var(--text-muted)' }}>← Proyectos</Link>
        <h1>{proyecto.id_req}</h1>
        <p>{proyecto.cliente} — {proyecto.modelo} — {proyecto.cantidad} equipos</p>
      </div>

      <div className="grid grid-4" style={{ marginBottom: '1.5rem' }}>
        <div className="card card-metric"><div className="label">Avance</div><div className="value">{proyecto.avance_pct || 0}%</div></div>
        <div className="card card-metric"><div className="label">Estado</div><div className="value" style={{ fontSize: '1rem' }}>{proyecto.estado}</div></div>
        <div className="card card-metric"><div className="label">SLA</div><div className="value"><span className={`badge badge-${proyecto.sla_alerta === 'rojo' ? 'red' : proyecto.sla_alerta === 'amarillo' ? 'yellow' : 'green'}`}>{proyecto.sla_alerta}</span></div></div>
        <div className="card card-metric"><div className="label">Fecha límite</div><div className="value" style={{ fontSize: '1rem' }}>{proyecto.fecha_limite}</div></div>
      </div>

      <div className="tabs">
        {['equipos', 'info'].map(t => (
          <button key={t} className={`tab${tab === t ? ' active' : ''}`} onClick={() => setTab(t)}>
            {t === 'equipos' ? 'Equipos / Lote' : 'Información'}
          </button>
        ))}
      </div>

      {tab === 'equipos' && (
        <div className="card">
          <div style={{ display: 'flex', gap: '.5rem', marginBottom: '1rem', flexWrap: 'wrap' }}>
            <button className="btn btn-secondary btn-sm" onClick={handleExport}>Exportar Excel</button>
            <button className="btn btn-secondary btn-sm" onClick={() => handleBulk('estado_clonado', 'OK')} disabled={!selected.length}>Marcar Clonados OK</button>
            <button className="btn btn-secondary btn-sm" onClick={() => {
              const t = prompt('Técnico:')
              if (t) handleBulk('tecnico', t)
            }} disabled={!selected.length}>Asignar Técnico</button>
          </div>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th><input type="checkbox" onChange={e => setSelected(e.target.checked ? equipos.map(x => x.id) : [])} /></th>
                  <th>Item</th><th>Serie</th><th>Hostname</th><th>MAC</th><th>Técnico</th>
                  <th>Estado</th><th>Clonado</th><th>QC</th><th>Empaque</th><th>Acciones</th>
                </tr>
              </thead>
              <tbody>
                {equipos.map(eq => (
                  <tr key={eq.id}>
                    <td><input type="checkbox" checked={selected.includes(eq.id)} onChange={e => setSelected(e.target.checked ? [...selected, eq.id] : selected.filter(x => x !== eq.id))} /></td>
                    <td>{eq.num_item}</td>
                    <td><input className="form-input" style={{ minWidth: 100, padding: '.25rem .5rem' }} defaultValue={eq.num_serie || ''} onBlur={e => updateEquipo(eq.id, { num_serie: e.target.value }).then(load)} /></td>
                    <td>{eq.hostname}</td>
                    <td><input className="form-input" style={{ minWidth: 120, padding: '.25rem .5rem' }} defaultValue={eq.mac_address || ''} onBlur={e => updateEquipo(eq.id, { mac_address: e.target.value }).then(load)} /></td>
                    <td>{eq.tecnico}</td>
                    <td><span className="badge badge-gray">{eq.estado_general}</span></td>
                    <td><span className={`badge badge-${eq.estado_clonado === 'OK' ? 'green' : eq.estado_clonado === 'Fallido' ? 'red' : 'yellow'}`}>{eq.estado_clonado}</span></td>
                    <td>{eq.qc_visual}</td>
                    <td>{eq.empacado}</td>
                    <td><Link to={`/equipos/${eq.id}`} className="btn btn-secondary btn-sm">Trazabilidad</Link></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === 'info' && (
        <div className="card">
          <dl style={{ display: 'grid', gridTemplateColumns: '160px 1fr', gap: '.75rem', fontSize: '.875rem' }}>
            <dt style={{ color: 'var(--text-muted)' }}>Orden compra</dt><dd>{proyecto.orden_compra || '—'}</dd>
            <dt style={{ color: 'var(--text-muted)' }}>Prioridad</dt><dd>{proyecto.prioridad}</dd>
            <dt style={{ color: 'var(--text-muted)' }}>RAM / SSD</dt><dd>{proyecto.ram_gb}GB / {proyecto.ssd_gb}GB</dd>
            <dt style={{ color: 'var(--text-muted)' }}>Método clonado</dt><dd>{proyecto.metodo_clonado}</dd>
            <dt style={{ color: 'var(--text-muted)' }}>Observaciones</dt><dd>{proyecto.observaciones || '—'}</dd>
          </dl>
        </div>
      )}
    </>
  )
}
