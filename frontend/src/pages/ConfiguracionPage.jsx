import { useEffect, useState } from 'react'
import { fetchImagenes, createImagen, createConfig } from '../services/api'

export default function ConfiguracionPage() {
  const [imagenes, setImagenes] = useState([])
  const [tab, setTab] = useState('imagenes')
  const [imgForm, setImgForm] = useState({ nombre: '', version: '', sistema_operativo: '', descripcion: '' })
  const [cfgForm, setCfgForm] = useState({ id_req: '', imagen_id: '', version: '1.0', software_instalado: [], scripts_ejecutados: [] })

  useEffect(() => { fetchImagenes().then(setImagenes) }, [])

  const handleImg = async (e) => {
    e.preventDefault()
    await createImagen(imgForm)
    fetchImagenes().then(setImagenes)
    setImgForm({ nombre: '', version: '', sistema_operativo: '', descripcion: '' })
  }

  const handleCfg = async (e) => {
    e.preventDefault()
    await createConfig({ ...cfgForm, imagen_id: cfgForm.imagen_id ? +cfgForm.imagen_id : null })
    alert('Configuración registrada')
  }

  return (
    <>
      <div className="page-header"><h1>Configuración Masiva</h1><p>Imágenes maestras, software y scripts por proyecto</p></div>
      <div className="tabs">
        <button className={`tab${tab === 'imagenes' ? ' active' : ''}`} onClick={() => setTab('imagenes')}>Imágenes</button>
        <button className={`tab${tab === 'config' ? ' active' : ''}`} onClick={() => setTab('config')}>Config por Proyecto</button>
      </div>
      {tab === 'imagenes' ? (
        <div className="grid grid-2">
          <div className="card">
            <h3 style={{ marginBottom: '1rem' }}>Catálogo de Imágenes</h3>
            <div className="table-wrap">
              <table>
                <thead><tr><th>Nombre</th><th>Versión</th><th>SO</th></tr></thead>
                <tbody>{imagenes.map(i => <tr key={i.id}><td>{i.nombre}</td><td>{i.version}</td><td>{i.sistema_operativo}</td></tr>)}</tbody>
              </table>
            </div>
          </div>
          <div className="card">
            <h3 style={{ marginBottom: '1rem' }}>Nueva Imagen</h3>
            <form onSubmit={handleImg}>
              <div className="form-group"><label>Nombre</label><input className="form-input" required value={imgForm.nombre} onChange={e => setImgForm({ ...imgForm, nombre: e.target.value })} /></div>
              <div className="form-row">
                <div className="form-group"><label>Versión</label><input className="form-input" required value={imgForm.version} onChange={e => setImgForm({ ...imgForm, version: e.target.value })} /></div>
                <div className="form-group"><label>SO</label><input className="form-input" required value={imgForm.sistema_operativo} onChange={e => setImgForm({ ...imgForm, sistema_operativo: e.target.value })} /></div>
              </div>
              <button className="btn btn-primary">Registrar Imagen</button>
            </form>
          </div>
        </div>
      ) : (
        <div className="card" style={{ maxWidth: 560 }}>
          <form onSubmit={handleCfg}>
            <div className="form-group"><label>Proyecto *</label><input className="form-input" required value={cfgForm.id_req} onChange={e => setCfgForm({ ...cfgForm, id_req: e.target.value })} /></div>
            <div className="form-group"><label>Imagen</label><select className="form-select" value={cfgForm.imagen_id} onChange={e => setCfgForm({ ...cfgForm, imagen_id: e.target.value })}><option value="">— Seleccionar —</option>{imagenes.map(i => <option key={i.id} value={i.id}>{i.nombre} v{i.version}</option>)}</select></div>
            <div className="form-group"><label>Software (separado por coma)</label><input className="form-input" placeholder="Office, Chrome, VPN..." onChange={e => setCfgForm({ ...cfgForm, software_instalado: e.target.value.split(',').map(s => s.trim()).filter(Boolean) })} /></div>
            <button className="btn btn-primary">Guardar Configuración</button>
          </form>
        </div>
      )}
    </>
  )
}
