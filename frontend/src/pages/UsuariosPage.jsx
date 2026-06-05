import { useEffect, useState } from 'react'
import { fetchUsuarios, registerUser } from '../services/api'

const ROLES = ['admin', 'comercial', 'ejecutivo', 'tecnico', 'qc', 'logistica', 'readonly']

export default function UsuariosPage() {
  const [items, setItems] = useState([])
  const [form, setForm] = useState({ nombre: '', email: '', username: '', password: '', rol: 'ejecutivo' })

  useEffect(() => { fetchUsuarios().then(setItems) }, [])

  const handleCreate = async (e) => {
    e.preventDefault()
    await registerUser(form)
    fetchUsuarios().then(setItems)
    setForm({ nombre: '', email: '', username: '', password: '', rol: 'tecnico' })
  }

  return (
    <>
      <div className="page-header"><h1>Usuarios</h1><p>Administración de roles y accesos</p></div>
      <div className="grid grid-2">
        <div className="card">
          <div className="table-wrap">
            <table>
              <thead><tr><th>Nombre</th><th>Usuario</th><th>Rol</th><th>Activo</th></tr></thead>
              <tbody>{items.map(u => (
                <tr key={u.id}><td>{u.nombre}</td><td>{u.username}</td><td><span className="badge badge-blue">{u.rol}</span></td><td>{u.activo ? '✓' : '✗'}</td></tr>
              ))}</tbody>
            </table>
          </div>
        </div>
        <div className="card">
          <h3 style={{ marginBottom: '1rem' }}>Nuevo Usuario</h3>
          <form onSubmit={handleCreate}>
            {['nombre','email','username','password'].map(f => (
              <div key={f} className="form-group">
                <label>{f}</label>
                <input className="form-input" type={f === 'password' ? 'password' : f === 'email' ? 'email' : 'text'} required value={form[f]} onChange={e => setForm({ ...form, [f]: e.target.value })} />
              </div>
            ))}
            <div className="form-group"><label>Rol</label><select className="form-select" value={form.rol} onChange={e => setForm({ ...form, rol: e.target.value })}>{ROLES.map(r => <option key={r}>{r}</option>)}</select></div>
            <button className="btn btn-primary">Crear Usuario</button>
          </form>
        </div>
      </div>
    </>
  )
}
