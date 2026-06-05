import { useEffect, useState } from 'react'
import { fetchClientes, createCliente } from '../services/api'

export default function ClientesPage() {
  const [items, setItems] = useState([])
  const [showModal, setShowModal] = useState(false)
  const [form, setForm] = useState({ razon_social: '', nit: '', contacto_nombre: '', contacto_email: '', sla_dias_default: 5 })

  const load = () => fetchClientes().then(setItems)
  useEffect(() => { load() }, [])

  const handleCreate = async (e) => {
    e.preventDefault()
    await createCliente(form)
    setShowModal(false)
    load()
  }

  return (
    <>
      <div className="page-header" style={{ display: 'flex', justifyContent: 'space-between' }}>
        <div><h1>Clientes</h1><p>Catálogo de clientes y SLA contractual</p></div>
        <button className="btn btn-primary btn-sm" onClick={() => setShowModal(true)}>+ Cliente</button>
      </div>
      <div className="card">
        <div className="table-wrap">
          <table>
            <thead><tr><th>Razón Social</th><th>NIT</th><th>Contacto</th><th>Email</th><th>SLA días</th></tr></thead>
            <tbody>{items.map(c => (
              <tr key={c.id}><td>{c.razon_social}</td><td>{c.nit || '—'}</td><td>{c.contacto_nombre || '—'}</td><td>{c.contacto_email || '—'}</td><td>{c.sla_dias_default}</td></tr>
            ))}</tbody>
          </table>
        </div>
      </div>
      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal" onClick={e => e.stopPropagation()}>
            <h2>Nuevo Cliente</h2>
            <form onSubmit={handleCreate}>
              <div className="form-group"><label>Razón social *</label><input className="form-input" required value={form.razon_social} onChange={e => setForm({ ...form, razon_social: e.target.value })} /></div>
              <div className="form-row">
                <div className="form-group"><label>NIT</label><input className="form-input" value={form.nit} onChange={e => setForm({ ...form, nit: e.target.value })} /></div>
                <div className="form-group"><label>SLA días</label><input className="form-input" type="number" value={form.sla_dias_default} onChange={e => setForm({ ...form, sla_dias_default: +e.target.value })} /></div>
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
