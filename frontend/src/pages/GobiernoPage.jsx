import { useEffect, useState } from 'react'
import { fetchDocumentos, createDocumento, fetchBitacoras, createBitacora } from '../services/api'

export default function GobiernoPage() {
  const [docs, setDocs] = useState([])
  const [bitacoras, setBitacoras] = useState([])
  const [tab, setTab] = useState('docs')

  const load = () => {
    fetchDocumentos().then(setDocs)
    fetchBitacoras().then(setBitacoras)
  }
  useEffect(() => { load() }, [])

  const [docForm, setDocForm] = useState({ titulo: '', tipo: 'procedimiento', version: '1.0', contenido: '' })
  const [bitForm, setBitForm] = useState({ fecha: new Date().toISOString().slice(0, 10), turno: 'A', supervisor: '', novedades: '', equipos_procesados: 0, incidentes: 0 })

  return (
    <>
      <div className="page-header"><h1>Gobierno Documental</h1><p>Procedimientos, políticas y bitácoras de turno</p></div>
      <div className="tabs">
        <button className={`tab${tab === 'docs' ? ' active' : ''}`} onClick={() => setTab('docs')}>Documentos</button>
        <button className={`tab${tab === 'bitacoras' ? ' active' : ''}`} onClick={() => setTab('bitacoras')}>Bitácoras</button>
      </div>
      {tab === 'docs' ? (
        <div className="grid grid-2">
          <div className="card">
            <h3 style={{ marginBottom: '1rem' }}>Control Documental</h3>
            {docs.map(d => (
              <div key={d.id} style={{ padding: '.75rem', borderBottom: '1px solid var(--border)' }}>
                <strong>{d.titulo}</strong> <span className="badge badge-gray">{d.tipo} v{d.version}</span>
                <p style={{ fontSize: '.8rem', color: 'var(--text-muted)', marginTop: '.25rem' }}>{d.contenido?.slice(0, 120)}...</p>
              </div>
            ))}
          </div>
          <div className="card">
            <h3 style={{ marginBottom: '1rem' }}>Nuevo Documento</h3>
            <form onSubmit={async (e) => { e.preventDefault(); await createDocumento(docForm); load(); setDocForm({ titulo: '', tipo: 'procedimiento', version: '1.0', contenido: '' }) }}>
              <div className="form-group"><label>Título</label><input className="form-input" required value={docForm.titulo} onChange={e => setDocForm({ ...docForm, titulo: e.target.value })} /></div>
              <div className="form-row">
                <div className="form-group"><label>Tipo</label><select className="form-select" value={docForm.tipo} onChange={e => setDocForm({ ...docForm, tipo: e.target.value })}><option>procedimiento</option><option>politica</option><option>instructivo</option></select></div>
                <div className="form-group"><label>Versión</label><input className="form-input" value={docForm.version} onChange={e => setDocForm({ ...docForm, version: e.target.value })} /></div>
              </div>
              <div className="form-group"><label>Contenido</label><textarea className="form-textarea" rows={5} value={docForm.contenido} onChange={e => setDocForm({ ...docForm, contenido: e.target.value })} /></div>
              <button className="btn btn-primary">Publicar</button>
            </form>
          </div>
        </div>
      ) : (
        <div className="grid grid-2">
          <div className="card">
            <h3 style={{ marginBottom: '1rem' }}>Bitácoras de Turno</h3>
            {bitacoras.map(b => (
              <div key={b.id} style={{ padding: '.75rem', borderBottom: '1px solid var(--border)' }}>
                <strong>{b.fecha} — Turno {b.turno}</strong> ({b.supervisor})
                <p style={{ fontSize: '.875rem', marginTop: '.25rem' }}>{b.novedades}</p>
                <small style={{ color: 'var(--text-muted)' }}>{b.equipos_procesados} equipos, {b.incidentes} incidentes</small>
              </div>
            ))}
          </div>
          <div className="card">
            <h3 style={{ marginBottom: '1rem' }}>Nueva Bitácora</h3>
            <form onSubmit={async (e) => { e.preventDefault(); await createBitacora(bitForm); load() }}>
              <div className="form-row">
                <div className="form-group"><label>Fecha</label><input className="form-input" type="date" value={bitForm.fecha} onChange={e => setBitForm({ ...bitForm, fecha: e.target.value })} /></div>
                <div className="form-group"><label>Turno</label><select className="form-select" value={bitForm.turno} onChange={e => setBitForm({ ...bitForm, turno: e.target.value })}><option>A</option><option>B</option></select></div>
              </div>
              <div className="form-group"><label>Supervisor</label><input className="form-input" required value={bitForm.supervisor} onChange={e => setBitForm({ ...bitForm, supervisor: e.target.value })} /></div>
              <div className="form-group"><label>Novedades</label><textarea className="form-textarea" rows={4} required value={bitForm.novedades} onChange={e => setBitForm({ ...bitForm, novedades: e.target.value })} /></div>
              <button className="btn btn-primary">Registrar</button>
            </form>
          </div>
        </div>
      )}
    </>
  )
}
