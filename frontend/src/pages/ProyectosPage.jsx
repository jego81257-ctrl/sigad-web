import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { fetchRequerimientos, createRequerimiento, fetchClientes } from '../services/api'
import { useAuth } from '../context/AuthContext'

const ESTADOS = ['En Proceso', 'QC Pendiente', 'Listo Despacho', 'Despachado', 'Cancelado']

export default function ProyectosPage() {
  const { user } = useAuth()
  const [data, setData] = useState({ items: [] })
  const [clientes, setClientes] = useState([])
  const [showModal, setShowModal] = useState(false)
  const [view, setView] = useState('table')
  const [filtro, setFiltro] = useState('')
  const [form, setForm] = useState({
    id_req: '', cliente: '', cantidad: 10, modelo: '', ram_gb: 16, ssd_gb: 512,
    metodo_clonado: 'MDT', fecha_limite: '', orden_compra: '', prioridad: 'Normal', sla_dias: 5,
  })
  const [error, setError] = useState('')

  const load = () => fetchRequerimientos({ estado: filtro || undefined }).then(setData)
  useEffect(() => { load(); fetchClientes().then(setClientes).catch(() => {}) }, [filtro])

  const handleCreate = async (e) => {
    e.preventDefault()
    try {
      await createRequerimiento(form)
      setShowModal(false)
      load()
    } catch (err) { setError(err.message) }
  }

  const canCreate = user?.rol === 'admin' || user?.rol === 'comercial' || user?.rol === 'ejecutivo'

  return (
    <>
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <h1>Proyectos</h1>
          <p>Gestión de requerimientos comerciales y seguimiento de avance</p>
        </div>
        <div style={{ display: 'flex', gap: '.5rem' }}>
          <button className={`btn ${view === 'kanban' ? 'btn-primary' : 'btn-secondary'} btn-sm`} onClick={() => setView('kanban')}>Kanban</button>
          <button className={`btn ${view === 'table' ? 'btn-primary' : 'btn-secondary'} btn-sm`} onClick={() => setView('table')}>Tabla</button>
          {canCreate && <button className="btn btn-primary btn-sm" onClick={() => setShowModal(true)}>+ Nuevo Proyecto</button>}
        </div>
      </div>

      <div style={{ marginBottom: '1rem' }}>
        <select className="form-select" style={{ maxWidth: 200 }} value={filtro} onChange={e => setFiltro(e.target.value)}>
          <option value="">Todos los estados</option>
          {ESTADOS.map(e => <option key={e} value={e}>{e}</option>)}
        </select>
      </div>

      {view === 'kanban' ? (
        <div className="kanban">
          {ESTADOS.map(estado => (
            <div key={estado} className="kanban-col">
              <h3>{estado}</h3>
              {data.items.filter(p => p.estado === estado).map(p => (
                <Link key={p.id_req} to={`/proyectos/${p.id_req}`} className="kanban-card" style={{ display: 'block', color: 'inherit' }}>
                  <strong>{p.id_req}</strong>
                  <div>{p.cliente}</div>
                  <div className="progress-bar" style={{ marginTop: '.5rem' }}>
                    <div className="progress-fill" style={{ width: `${p.avance_pct || 0}%` }} />
                  </div>
                  <span className={`badge badge-${p.sla_alerta === 'rojo' ? 'red' : p.sla_alerta === 'amarillo' ? 'yellow' : 'green'}`} style={{ marginTop: '.35rem' }}>
                    {p.avance_pct || 0}%
                  </span>
                </Link>
              ))}
            </div>
          ))}
        </div>
      ) : (
        <div className="card">
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Código</th><th>Cliente</th><th>Cantidad</th><th>Modelo</th>
                  <th>Avance</th><th>Estado</th><th>SLA</th><th>Fecha límite</th>
                </tr>
              </thead>
              <tbody>
                {data.items.map(p => (
                  <tr key={p.id_req}>
                    <td><Link to={`/proyectos/${p.id_req}`}>{p.id_req}</Link></td>
                    <td>{p.cliente}</td>
                    <td>{p.equipos_count}/{p.cantidad}</td>
                    <td>{p.modelo}</td>
                    <td>
                      <div className="progress-bar" style={{ width: 80 }}>
                        <div className="progress-fill" style={{ width: `${p.avance_pct || 0}%` }} />
                      </div>
                      <small>{p.avance_pct || 0}%</small>
                    </td>
                    <td><span className="badge badge-blue">{p.estado}</span></td>
                    <td><span className={`badge badge-${p.sla_alerta === 'rojo' ? 'red' : p.sla_alerta === 'amarillo' ? 'yellow' : 'green'}`}>{p.sla_alerta || 'verde'}</span></td>
                    <td>{p.fecha_limite}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal" onClick={e => e.stopPropagation()}>
            <h2>Nuevo Proyecto</h2>
            {error && <div className="alert alert-error">{error}</div>}
            <form onSubmit={handleCreate}>
              <div className="form-row">
                <div className="form-group"><label>Código *</label><input className="form-input" required value={form.id_req} onChange={e => setForm({ ...form, id_req: e.target.value.toUpperCase() })} /></div>
                <div className="form-group"><label>Cliente *</label><input className="form-input" required list="clientes-list" value={form.cliente} onChange={e => setForm({ ...form, cliente: e.target.value })} /><datalist id="clientes-list">{clientes.map(c => <option key={c.id} value={c.razon_social} />)}</datalist></div>
              </div>
              <div className="form-row">
                <div className="form-group"><label>Cantidad *</label><input className="form-input" type="number" required min={1} value={form.cantidad} onChange={e => setForm({ ...form, cantidad: +e.target.value })} /></div>
                <div className="form-group"><label>Modelo *</label><input className="form-input" required value={form.modelo} onChange={e => setForm({ ...form, modelo: e.target.value })} /></div>
              </div>
              <div className="form-row">
                <div className="form-group"><label>RAM (GB)</label><input className="form-input" type="number" value={form.ram_gb} onChange={e => setForm({ ...form, ram_gb: +e.target.value })} /></div>
                <div className="form-group"><label>SSD (GB)</label><input className="form-input" type="number" value={form.ssd_gb} onChange={e => setForm({ ...form, ssd_gb: +e.target.value })} /></div>
              </div>
              <div className="form-row">
                <div className="form-group"><label>Método clonado</label><select className="form-select" value={form.metodo_clonado} onChange={e => setForm({ ...form, metodo_clonado: e.target.value })}><option>MDT</option><option>WDS</option><option>Clonezilla</option><option>Acronis</option><option>Manual</option></select></div>
                <div className="form-group"><label>Fecha límite *</label><input className="form-input" type="date" required value={form.fecha_limite} onChange={e => setForm({ ...form, fecha_limite: e.target.value })} /></div>
              </div>
              <div className="form-row">
                <div className="form-group"><label>Orden compra</label><input className="form-input" value={form.orden_compra} onChange={e => setForm({ ...form, orden_compra: e.target.value })} /></div>
                <div className="form-group"><label>Prioridad</label><select className="form-select" value={form.prioridad} onChange={e => setForm({ ...form, prioridad: e.target.value })}><option>Normal</option><option>Alta</option><option>Urgente</option></select></div>
              </div>
              <div className="modal-actions">
                <button type="button" className="btn btn-secondary" onClick={() => setShowModal(false)}>Cancelar</button>
                <button type="submit" className="btn btn-primary">Crear Proyecto</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </>
  )
}
