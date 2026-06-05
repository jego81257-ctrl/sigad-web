import { useState } from 'react'
import { createChecklist } from '../services/api'

const CATEGORIAS = {
  Hardware: [
    { key: 'chasis_ok', label: 'Chasis integridad', req: true },
    { key: 'puertos_ok', label: 'Puertos funcionales', req: true },
    { key: 'pantalla_ok', label: 'Pantalla OK', req: false },
    { key: 'ram_ok', label: 'RAM instalada', req: false },
    { key: 'ssd_ok', label: 'SSD verificado', req: false },
    { key: 'bateria_ok', label: 'Batería', req: false },
  ],
  Software: [
    { key: 'so_ok', label: 'SO instalado', req: true },
    { key: 'hostname_ok', label: 'Hostname correcto', req: true },
    { key: 'drivers_ok', label: 'Drivers', req: false },
    { key: 'software_corp_ok', label: 'Software corporativo', req: false },
    { key: 'licencias_ok', label: 'Licencias', req: false },
  ],
  Red: [
    { key: 'red_ok', label: 'Conectividad', req: true },
    { key: 'ip_ok', label: 'IP asignada', req: false },
    { key: 'dns_ok', label: 'DNS', req: false },
    { key: 'dominio_ok', label: 'Dominio', req: false },
    { key: 'vpn_ok', label: 'VPN', req: false },
  ],
  Seguridad: [
    { key: 'antivirus_ok', label: 'Antivirus activo', req: true },
    { key: 'backup_ok', label: 'Backup', req: false },
    { key: 'bitlocker_ok', label: 'BitLocker', req: false },
    { key: 'gpo_ok', label: 'Políticas GPO', req: false },
  ],
  Empaque: [
    { key: 'cargador_ok', label: 'Cargador incluido', req: true },
    { key: 'accesorios_ok', label: 'Accesorios', req: false },
    { key: 'manual_ok', label: 'Manual', req: false },
    { key: 'caja_sellada_ok', label: 'Caja sellada', req: true },
    { key: 'etiqueta_ext_ok', label: 'Etiqueta externa', req: false },
  ],
  Documentación: [
    { key: 'acta_ok', label: 'Acta incluida', req: false },
    { key: 'lista_equipos_ok', label: 'Lista equipos', req: false },
    { key: 'certificado_qc_ok', label: 'Certificado QC', req: false },
  ],
}

export default function QCPage() {
  const [step, setStep] = useState(0)
  const [checks, setChecks] = useState({})
  const [meta, setMeta] = useState({ id_req: '', equipo_id: '', num_serie: '', tecnico_qc: '', observaciones: '' })
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const cats = Object.keys(CATEGORIAS)

  const toggle = (key) => setChecks(c => ({ ...c, [key]: !c[key] }))

  const handleSubmit = async () => {
    setError('')
    const payload = {
      ...meta,
      equipo_id: +meta.equipo_id,
      ...checks,
      resultado: result,
      chasis_ok: !!checks.chasis_ok,
      puertos_ok: !!checks.puertos_ok,
      so_ok: !!checks.so_ok,
      hostname_ok: !!checks.hostname_ok,
      red_ok: !!checks.red_ok,
      antivirus_ok: !!checks.antivirus_ok,
      cargador_ok: !!checks.cargador_ok,
      caja_sellada_ok: !!checks.caja_sellada_ok,
    }
    Object.values(CATEGORIAS).flat().forEach(({ key }) => {
      if (payload[key] === undefined) payload[key] = false
    })
    try {
      await createChecklist(payload)
      alert('Checklist registrado correctamente')
      setStep(0); setChecks({}); setMeta({ id_req: '', equipo_id: '', num_serie: '', tecnico_qc: '', observaciones: '' })
    } catch (e) { setError(e.message) }
  }

  return (
    <>
      <div className="page-header"><h1>Control de Calidad</h1><p>Checklist profesional — 6 categorías</p></div>
      {error && <div className="alert alert-error">{error}</div>}

      <div className="card">
        <div style={{ display: 'flex', gap: '.5rem', marginBottom: '1.5rem', flexWrap: 'wrap' }}>
          {cats.map((c, i) => (
            <button key={c} className={`btn btn-sm ${step === i ? 'btn-primary' : 'btn-secondary'}`} onClick={() => setStep(i)}>{c}</button>
          ))}
          <button className={`btn btn-sm ${step === cats.length ? 'btn-primary' : 'btn-secondary'}`} onClick={() => setStep(cats.length)}>Resultado</button>
        </div>

        {step < cats.length ? (
          <>
            <h3>{cats[step]}</h3>
            <div className="checkbox-grid" style={{ marginTop: '1rem' }}>
              {CATEGORIAS[cats[step]].map(({ key, label, req }) => (
                <label key={key} className="checkbox-item">
                  <input type="checkbox" checked={!!checks[key]} onChange={() => toggle(key)} />
                  {label} {req && <span className="badge badge-red" style={{ fontSize: '.6rem' }}>OBL</span>}
                </label>
              ))}
            </div>
          </>
        ) : (
          <>
            <div className="form-row">
              <div className="form-group"><label>Proyecto *</label><input className="form-input" value={meta.id_req} onChange={e => setMeta({ ...meta, id_req: e.target.value })} /></div>
              <div className="form-group"><label>ID Equipo *</label><input className="form-input" type="number" value={meta.equipo_id} onChange={e => setMeta({ ...meta, equipo_id: e.target.value })} /></div>
            </div>
            <div className="form-row">
              <div className="form-group"><label>N° Serie *</label><input className="form-input" value={meta.num_serie} onChange={e => setMeta({ ...meta, num_serie: e.target.value })} /></div>
              <div className="form-group"><label>Técnico QC *</label><input className="form-input" value={meta.tecnico_qc} onChange={e => setMeta({ ...meta, tecnico_qc: e.target.value })} /></div>
            </div>
            <div className="form-group"><label>Observaciones</label><textarea className="form-textarea" rows={3} value={meta.observaciones} onChange={e => setMeta({ ...meta, observaciones: e.target.value })} /></div>
            <div style={{ display: 'flex', gap: '.75rem', marginTop: '1rem' }}>
              <button className={`btn ${result === 'Aprobado' ? 'btn-primary' : 'btn-secondary'}`} onClick={() => setResult('Aprobado')}>Aprobado</button>
              <button className={`btn ${result === 'Rechazado' ? 'btn-danger' : 'btn-secondary'}`} onClick={() => setResult('Rechazado')}>Rechazado</button>
            </div>
            {result && <button className="btn btn-primary" style={{ marginTop: '1rem' }} onClick={handleSubmit}>Registrar QC</button>}
          </>
        )}

        {step < cats.length && (
          <div style={{ marginTop: '1.5rem', display: 'flex', justifyContent: 'space-between' }}>
            <button className="btn btn-secondary btn-sm" disabled={step === 0} onClick={() => setStep(s => s - 1)}>Anterior</button>
            <button className="btn btn-primary btn-sm" onClick={() => setStep(s => s + 1)}>Siguiente</button>
          </div>
        )}
      </div>
    </>
  )
}
