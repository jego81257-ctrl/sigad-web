import { useEffect, useState } from 'react'
import { fetchDespachos, createDespacho, updateDespachoEstado } from '../services/api'

export default function DespachosPage() {
  const [items, setItems] = useState([])
  const [showModal, setShowModal] = useState(false)
  const [form, setForm] = useState({
    id_req: '', transportadora: '', guia: '', conductor: '', placa: '', fecha_despacho: '', observaciones: '',
  })

  const load = () => fetchDespachos().then(setItems)
  useEffect(() => { load() }, [])

  const handleCreate = async (e) => {
    e.preventDefault()
    try {
      await createDespacho(form)
      setShowModal(false)
      load()
    } catch (err) { alert(err.message) }
  }

  return (
    <>
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between' }}>
        <div><h1>Despachos</h1><p>Gestión logística y tracking de entregas</p></div>
        <button className="btn btn-primary btn-sm" onClick={() => setShowModal(true)}>+ Nuevo Despacho</button>
      </div>
      <div className="card">
        <div className="table-wrap">
          <table>
            <thead><tr><th>ID</th><th>Proyecto</th><th>Transportadora</th><th>Guía</th><th>Fecha</th><th>Estado</th><th>Acciones</th></tr></thead>
            <tbody>
              {items.map(d => (
                <tr key={d.id}>
                  <td>{d.id}</td><td>{d.id_req}</td><td>{d.transportadora}</td><td>{d.guia}</td>
                  <td>{d.fecha_despacho}</td>
                  <td><span className="badge badge-blue">{d.estado}</span></td>
                  <td>
                    <select className="form-select" style={{ padding: '.25rem', fontSize: '.8rem' }} value={d.estado} onChange={e => updateDespachoEstado(d.id, e.target.value).then(load)}>
                      <option>En Tránsito</option><option>Entregado</option><option>Problemas</option>
                    </select>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal" onClick={e => e.stopPropagation()}>
            <h2>Registrar Despacho</h2>
            <form onSubmit={handleCreate}>
              {['id_req','transportadora','guia','conductor','placa'].map(f => (
                <div key={f} className="form-group">
                  <label>{f.replace('_', ' ')}</label>
                  <input className="form-input" required={f !== 'observaciones'} value={form[f]} onChange={e => setForm({ ...form, [f]: e.target.value })} />
                </div>
              ))}
              <div className="form-group"><label>Fecha despacho</label><input className="form-input" type="date" required value={form.fecha_despacho} onChange={e => setForm({ ...form, fecha_despacho: e.target.value })} /></div>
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
