import { useEffect, useState } from 'react'
import { fetchCompatibilidad, validarCompatibilidad } from '../services/api'

export default function CompatibilidadPage() {
  const [items, setItems] = useState([])
  const [val, setVal] = useState({ modelo: '', ram_gb: 16, ssd_gb: 512, requiere_backup: false })
  const [result, setResult] = useState(null)

  useEffect(() => { fetchCompatibilidad().then(setItems) }, [])

  const handleValidar = async (e) => {
    e.preventDefault()
    setResult(await validarCompatibilidad(val))
  }

  return (
    <>
      <div className="page-header"><h1>Compatibilidad Hardware</h1><p>Catálogo de modelos y validación pre-proyecto</p></div>
      <div className="grid grid-2">
        <div className="card">
          <h3 style={{ marginBottom: '1rem' }}>Catálogo</h3>
          <div className="table-wrap">
            <table>
              <thead><tr><th>Marca</th><th>Modelo</th><th>RAM max</th><th>SSD max</th><th>Backup</th></tr></thead>
              <tbody>{items.map(m => (
                <tr key={m.id}><td>{m.marca}</td><td>{m.modelo}</td><td>{m.ram_max_gb}GB</td><td>{m.ssd_max_gb}GB</td><td>{m.soporta_backup ? '✓' : '✗'}</td></tr>
              ))}</tbody>
            </table>
          </div>
        </div>
        <div className="card">
          <h3 style={{ marginBottom: '1rem' }}>Validar Configuración</h3>
          <form onSubmit={handleValidar}>
            <div className="form-group"><label>Modelo</label><input className="form-input" required value={val.modelo} onChange={e => setVal({ ...val, modelo: e.target.value })} /></div>
            <div className="form-row">
              <div className="form-group"><label>RAM GB</label><input className="form-input" type="number" value={val.ram_gb} onChange={e => setVal({ ...val, ram_gb: +e.target.value })} /></div>
              <div className="form-group"><label>SSD GB</label><input className="form-input" type="number" value={val.ssd_gb} onChange={e => setVal({ ...val, ssd_gb: +e.target.value })} /></div>
            </div>
            <button className="btn btn-primary">Validar</button>
          </form>
          {result && (
            <div className={`alert ${result.compatible ? 'alert-success' : 'alert-error'}`} style={{ marginTop: '1rem' }}>
              {result.compatible ? 'Compatible' : 'Incompatible'}
              {result.alertas?.length > 0 && <ul>{result.alertas.map((a, i) => <li key={i}>{a}</li>)}</ul>}
            </div>
          )}
        </div>
      </div>
    </>
  )
}
