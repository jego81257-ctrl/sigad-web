import { useEffect, useState } from 'react'
import { fetchNoConformidades, createNoConformidad } from '../services/api'

export default function NoConformidadesPage() {
  const [items, setItems] = useState([])
  const [showModal, setShowModal] = useState(false)
  const [form, setForm] = useState({ equipo_id: '', categoria: 'Hardware', descripcion: '', causa: '', responsable: '', tiempo_perdido_min: 0 })

  const load = () => fetchNoConformidades().then(setItems)
  useEffect(() => { load() }, [])

  return (
    <>
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between' }}>
        <div><h1>No Conformidades</h1><p>Retrabajos, causas y tiempos perdidos</p></div>
        <button className="btn btn-primary btn-sm" onClick={() => setShowModal(true)}>+ Registrar</button>
      </div>
      <div className="card">
        <div className="table-wrap">
          <table>
            <thead><tr><th>ID</th><th>Equipo</th><th>Categoría</th><th>Descripción</th><th>Responsable</th><th>Tiempo perdido</th><th>Estado</th></tr></thead>
            <tbody>{items.map(n => (
              <tr key={n.id}>
                <td>{n.id}</td><td>{n.equipo_id}</td><td>{n.categoria}</td><td>{n.descripcion}</td>
                <td>{n.responsable || '—'}</td><td>{n.tiempo_perdido_min} min</td>
                <td><span className={`badge badge-${n.resuelto ? 'green' : 'red'}`}>{n.resuelto ? 'Resuelto' : 'Pendiente'}</span></td>
              </tr>
            ))}</tbody>
          </table>
        </div>
      </div>
      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal" onClick={e => e.stopPropagation()}>
            <h2>Nueva No Conformidad</h2>
            <form onSubmit={async (e) => { e.preventDefault(); await createNoConformidad({ ...form, equipo_id: +form.equipo_id }); setShowModal(false); load() }}>
              <div className="form-group"><label>ID Equipo *</label><input className="form-input" type="number" required value={form.equipo_id} onChange={e => setForm({ ...form, equipo_id: e.target.value })} /></div>
              <div className="form-group"><label>Categoría</label><select className="form-select" value={form.categoria} onChange={e => setForm({ ...form, categoria: e.target.value })}>{['Hardware','Software','Red','Seguridad','Empaque'].map(c => <option key={c}>{c}</option>)}</select></div>
              <div className="form-group"><label>Descripción *</label><textarea className="form-textarea" required value={form.descripcion} onChange={e => setForm({ ...form, descripcion: e.target.value })} /></div>
              <div className="modal-actions">
                <button type="button" className="btn btn-secondary" onClick={() => setShowModal(false)}>Cancelar</button>
                <button type="submit" className="btn btn-primary">Registrar</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </>
  )
}
