import { useState } from 'react'
import { createActa } from '../services/api'

export default function ActasPage() {
  const [form, setForm] = useState({ id_req: '', tipo: 'recepcion', firmante_nombre: '', firmante_cargo: '', cantidad_equipos: 1, observaciones: '' })
  const [msg, setMsg] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      await createActa({ ...form, cantidad_equipos: +form.cantidad_equipos })
      setMsg('Acta registrada correctamente')
    } catch (err) { setMsg(err.message) }
  }

  return (
    <>
      <div className="page-header"><h1>Actas</h1><p>Recepción y entrega con firmas digitales</p></div>
      {msg && <div className="alert alert-success">{msg}</div>}
      <div className="card" style={{ maxWidth: 560 }}>
        <form onSubmit={handleSubmit}>
          <div className="form-row">
            <div className="form-group"><label>Proyecto *</label><input className="form-input" required value={form.id_req} onChange={e => setForm({ ...form, id_req: e.target.value })} /></div>
            <div className="form-group"><label>Tipo</label><select className="form-select" value={form.tipo} onChange={e => setForm({ ...form, tipo: e.target.value })}><option value="recepcion">Recepción</option><option value="entrega">Entrega</option></select></div>
          </div>
          <div className="form-row">
            <div className="form-group"><label>Firmante *</label><input className="form-input" required value={form.firmante_nombre} onChange={e => setForm({ ...form, firmante_nombre: e.target.value })} /></div>
            <div className="form-group"><label>Cargo *</label><input className="form-input" required value={form.firmante_cargo} onChange={e => setForm({ ...form, firmante_cargo: e.target.value })} /></div>
          </div>
          <div className="form-group"><label>Cantidad equipos</label><input className="form-input" type="number" min={1} value={form.cantidad_equipos} onChange={e => setForm({ ...form, cantidad_equipos: e.target.value })} /></div>
          <div className="form-group"><label>Observaciones</label><textarea className="form-textarea" rows={3} value={form.observaciones} onChange={e => setForm({ ...form, observaciones: e.target.value })} /></div>
          <button className="btn btn-primary">Registrar Acta</button>
        </form>
      </div>
    </>
  )
}
