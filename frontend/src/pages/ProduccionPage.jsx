import { useEffect, useState } from 'react'
import { fetchProduccion, createProduccion } from '../services/api'

export default function ProduccionPage() {
  const [items, setItems] = useState([])
  const [fecha, setFecha] = useState(new Date().toISOString().slice(0, 10))
  const [showModal, setShowModal] = useState(false)
  const [form, setForm] = useState({ fecha: '', equipo_id: '', id_req: '', metodo_instalacion: 'MDT', estado: 'Completado', tecnico: '', turno: 'A' })

  const load = () => fetchProduccion({ fecha }).then(setItems)
  useEffect(() => { load() }, [fecha])

  const handleCreate = async (e) => {
    e.preventDefault()
    await createProduccion({ ...form, equipo_id: +form.equipo_id, fecha: form.fecha || fecha })
    setShowModal(false)
    load()
  }

  return (
    <>
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between' }}>
        <div><h1>Planilla de Producción</h1><p>Registro industrial diario por técnico</p></div>
        <button className="btn btn-primary btn-sm" onClick={() => setShowModal(true)}>+ Registro</button>
      </div>
      <div style={{ marginBottom: '1rem' }}>
        <input className="form-input" type="date" style={{ maxWidth: 200 }} value={fecha} onChange={e => setFecha(e.target.value)} />
      </div>
      <div className="card">
        <div className="table-wrap">
          <table>
            <thead><tr><th>N°</th><th>Fecha</th><th>ID Equipo</th><th>Proyecto</th><th>Método</th><th>Estado</th><th>Técnico</th><th>Turno</th></tr></thead>
            <tbody>{items.map((r, i) => (
              <tr key={r.id}><td>{i + 1}</td><td>{r.fecha}</td><td>{r.equipo_id}</td><td>{r.id_req}</td><td>{r.metodo_instalacion}</td><td><span className="badge badge-green">{r.estado}</span></td><td>{r.tecnico}</td><td>{r.turno}</td></tr>
            ))}</tbody>
          </table>
        </div>
      </div>
      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal" onClick={e => e.stopPropagation()}>
            <h2>Nuevo Registro</h2>
            <form onSubmit={handleCreate}>
              <div className="form-row">
                <div className="form-group"><label>ID Equipo *</label><input className="form-input" type="number" required value={form.equipo_id} onChange={e => setForm({ ...form, equipo_id: e.target.value })} /></div>
                <div className="form-group"><label>Proyecto</label><input className="form-input" value={form.id_req} onChange={e => setForm({ ...form, id_req: e.target.value })} /></div>
              </div>
              <div className="form-row">
                <div className="form-group"><label>Técnico *</label><input className="form-input" required value={form.tecnico} onChange={e => setForm({ ...form, tecnico: e.target.value })} /></div>
                <div className="form-group"><label>Turno</label><select className="form-select" value={form.turno} onChange={e => setForm({ ...form, turno: e.target.value })}><option>A</option><option>B</option></select></div>
              </div>
              <div className="form-row">
                <div className="form-group"><label>Método</label><select className="form-select" value={form.metodo_instalacion} onChange={e => setForm({ ...form, metodo_instalacion: e.target.value })}><option>MDT</option><option>WDS</option><option>Clonezilla</option><option>Manual</option></select></div>
                <div className="form-group"><label>Estado</label><select className="form-select" value={form.estado} onChange={e => setForm({ ...form, estado: e.target.value })}><option>Completado</option><option>En Proceso</option><option>Fallido</option></select></div>
              </div>
              <div className="modal-actions">
                <button type="button" className="btn btn-secondary" onClick={() => setShowModal(false)}>Cancelar</button>
                <button type="submit" className="btn btn-primary">Guardar</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </>
  )
}
