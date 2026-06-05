import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { fetchRequerimiento, fetchEquiposLote, updateEquipo, bulkUpdateEquipos, createEquipo, fetchRecepcionesPorReq, createRecepcion, fetchRecepcionFotos, uploadRecepcionFotos, replaceRecepcionFoto, deleteRecepcionFoto, fetchRecepcionObservaciones, createRecepcionObservacion, API_BASE_URL } from '../services/api'

export default function RecepcionDetailPage() {
  const { id } = useParams()
  const [proyecto, setProyecto] = useState(null)
  const [equipos, setEquipos] = useState([])
  const [recepciones, setRecepciones] = useState([])
  const [recepcionFotos, setRecepcionFotos] = useState([])
  const [recepcionObservaciones, setRecepcionObservaciones] = useState([])
  const [selectedRecepcionId, setSelectedRecepcionId] = useState(null)
  const [photoFiles, setPhotoFiles] = useState([])
  const [observationForm, setObservationForm] = useState({
    condicion_material: '',
    incidencias_detectadas: '',
    acciones_propuestas: '',
    etiqueta: '',
    observacion: '',
  })
  const [selected, setSelected] = useState([])
  const [form, setForm] = useState({ num_item: '', num_serie: '', hostname: '', marca: '', modelo: '' })
  const [recepcionForm, setRecepcionForm] = useState({
    tipo_recepcion: 'Equipo',
    estado_inicial: 'Recibido',
    fecha_ingreso: new Date().toISOString().slice(0, 16),
    referencia: '',
    observaciones: '',
  })
  const [message, setMessage] = useState('')

  const load = async () => {
    const proyectoData = await fetchRequerimiento(id)
    setProyecto(proyectoData)
    setEquipos(await fetchEquiposLote(id))
    setRecepciones(await fetchRecepcionesPorReq(id))
    setRecepcionForm(prev => ({ ...prev, referencia: proyectoData.orden_compra || proyectoData.id_req }))
  }

  useEffect(() => { load() }, [id])

  const handleBulkRecibido = async () => {
    if (!selected.length) return
    await bulkUpdateEquipos({ ids: selected, estado_general: 'Recibido' })
    setSelected([])
    setMessage('Estado actualizado a Recibido')
    load()
  }

  const handleAddEquipo = async (e) => {
    e.preventDefault()
    await createEquipo(id, form)
    setForm({ num_item: '', num_serie: '', hostname: '', marca: '', modelo: '' })
    load()
    setMessage('Equipo agregado para recepción')
  }

  const handleCreateRecepcion = async (e) => {
    e.preventDefault()
    if (!proyecto) return

    await createRecepcion({
      id_req: id,
      cliente: proyecto.cliente,
      referencia: recepcionForm.referencia,
      tipo_recepcion: recepcionForm.tipo_recepcion,
      estado_inicial: recepcionForm.estado_inicial,
      fecha_ingreso: recepcionForm.fecha_ingreso,
      observaciones: recepcionForm.observaciones,
    })

    setRecepcionForm(prev => ({ ...prev, observaciones: '' }))
    setMessage('Recepción registrada con éxito')
    load()
  }

  const loadRecepcionObservaciones = async (recepcionId) => {
    setRecepcionObservaciones(await fetchRecepcionObservaciones(recepcionId))
  }

  const loadRecepcionFotos = async (recepcionId) => {
    setSelectedRecepcionId(recepcionId)
    setRecepcionFotos(await fetchRecepcionFotos(recepcionId))
    await loadRecepcionObservaciones(recepcionId)
  }

  const handlePhotoFilesChange = (e) => {
    setPhotoFiles(Array.from(e.target.files || []))
  }

  const handleUploadPhotos = async (e) => {
    e.preventDefault()
    if (!selectedRecepcionId || !photoFiles.length) return
    await uploadRecepcionFotos(selectedRecepcionId, photoFiles)
    setPhotoFiles([])
    setMessage('Fotos de recepción cargadas')
    loadRecepcionFotos(selectedRecepcionId)
  }

  const handleDeletePhoto = async (photoId) => {
    await deleteRecepcionFoto(photoId)
    setMessage('Foto eliminada')
    if (selectedRecepcionId) loadRecepcionFotos(selectedRecepcionId)
  }

  const handleReplacePhoto = async (photoId, file) => {
    await replaceRecepcionFoto(photoId, file)
    setMessage('Foto reemplazada')
    if (selectedRecepcionId) loadRecepcionFotos(selectedRecepcionId)
  }

  const handleObservationChange = (field, value) => {
    setObservationForm(prev => ({ ...prev, [field]: value }))
  }

  const handleCreateObservation = async (e) => {
    e.preventDefault()
    if (!selectedRecepcionId) return

    await createRecepcionObservacion(selectedRecepcionId, observationForm)
    setObservationForm({
      condicion_material: '',
      incidencias_detectadas: '',
      acciones_propuestas: '',
      etiqueta: '',
      observacion: '',
    })
    setMessage('Observación registrada con éxito')
    loadRecepcionObservaciones(selectedRecepcionId)
  }

  const handleUpdateField = async (equipo, field, value) => {
    await updateEquipo(equipo.id, { [field]: value })
    load()
  }

  if (!proyecto) return <div className="spinner" />

  return (
    <>
      <div className="page-header">
        <Link to="/recepcion" style={{ fontSize: '.875rem', color: 'var(--text-muted)' }}>← Volver a Recepción</Link>
        <h1>{proyecto.id_req}</h1>
        <p>Recepción de equipos para el proyecto. Registra la recepción inicial y controla el ingreso físico.</p>
      </div>

      {message && <div className="alert alert-success">{message}</div>}

      <div className="card" style={{ marginBottom: '1.5rem' }}>
        <div className="grid grid-4">
          <div className="card card-metric"><div className="label">Cliente</div><div className="value">{proyecto.cliente}</div></div>
          <div className="card card-metric"><div className="label">Cantidad</div><div className="value">{proyecto.cantidad}</div></div>
          <div className="card card-metric"><div className="label">Recibidos</div><div className="value">{equipos.length}</div></div>
          <div className="card card-metric"><div className="label">Estado</div><div className="value">{proyecto.estado}</div></div>
        </div>
      </div>

      <div className="card" style={{ marginBottom: '1.5rem' }}>
        <h2 style={{ marginBottom: '1rem' }}>Registro de recepción</h2>
        <form className="form-grid" onSubmit={handleCreateRecepcion}>
          <div className="form-group"><label>Tipo de recepción</label><select className="form-select" value={recepcionForm.tipo_recepcion} onChange={e => setRecepcionForm({ ...recepcionForm, tipo_recepcion: e.target.value })}>
            <option>Equipo</option>
            <option>Material</option>
            <option>Documento</option>
            <option>Otro</option>
          </select></div>
          <div className="form-group"><label>Estado inicial</label><select className="form-select" value={recepcionForm.estado_inicial} onChange={e => setRecepcionForm({ ...recepcionForm, estado_inicial: e.target.value })}>
            <option>Recibido</option>
            <option>Pendiente Inspección</option>
            <option>Completo</option>
            <option>Incompleto</option>
            <option>Dañado</option>
          </select></div>
          <div className="form-group"><label>Fecha y hora ingreso</label><input className="form-input" type="datetime-local" required value={recepcionForm.fecha_ingreso} onChange={e => setRecepcionForm({ ...recepcionForm, fecha_ingreso: e.target.value })} /></div>
          <div className="form-group"><label>Referencia</label><input className="form-input" value={recepcionForm.referencia} onChange={e => setRecepcionForm({ ...recepcionForm, referencia: e.target.value })} /></div>
          <div className="form-group" style={{ gridColumn: 'span 2' }}><label>Observaciones</label><textarea className="form-input" rows={3} value={recepcionForm.observaciones} onChange={e => setRecepcionForm({ ...recepcionForm, observaciones: e.target.value })} /></div>
          <div className="modal-actions" style={{ gridColumn: 'span 2' }}>
            <button type="submit" className="btn btn-primary">Registrar recepción</button>
          </div>
        </form>
      </div>

      {recepciones.length > 0 && (
        <div className="card" style={{ marginBottom: '1.5rem' }}>
          <h2 style={{ marginBottom: '1rem' }}>Recepciones registradas</h2>
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>ID</th><th>Fecha ingreso</th><th>Tipo</th><th>Estado inicial</th><th>Referencia</th><th>Observaciones</th><th>Fotos</th></tr>
              </thead>
              <tbody>
                {recepciones.map(rec => (
                  <tr key={rec.id}>
                    <td>{rec.id}</td>
                    <td>{new Date(rec.fecha_ingreso).toLocaleString()}</td>
                    <td>{rec.tipo_recepcion}</td>
                    <td>{rec.estado_inicial}</td>
                    <td>{rec.referencia || '—'}</td>
                    <td>{rec.observaciones || '—'}</td>
                    <td><button className="btn btn-secondary btn-sm" onClick={() => loadRecepcionFotos(rec.id)}>Ver fotos</button></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {selectedRecepcionId && (
        <div className="card" style={{ marginBottom: '1.5rem' }}>
          <h2 style={{ marginBottom: '1rem' }}>Fotos de recepción #{selectedRecepcionId}</h2>
          <form className="form-grid" onSubmit={handleUploadPhotos}>
            <div className="form-group" style={{ gridColumn: 'span 2' }}>
              <label>Seleccionar fotos</label>
              <input className="form-input" type="file" accept="image/*" multiple onChange={handlePhotoFilesChange} />
            </div>
            <div className="form-group" style={{ gridColumn: 'span 2' }}>
              <button type="submit" className="btn btn-primary" disabled={!photoFiles.length}>Subir fotos</button>
              <span style={{ marginLeft: '1rem' }}>{photoFiles.length ? `${photoFiles.length} archivo(s) seleccionado(s)` : 'No hay archivos seleccionados'}</span>
            </div>
          </form>

          <div className="card" style={{ padding: '1rem', marginTop: '1rem', background: '#f8f9fb' }}>
            <h3 style={{ marginBottom: '1rem' }}>Observaciones estructuradas</h3>
            <form className="form-grid" onSubmit={handleCreateObservation}>
              <div className="form-group"><label>Condición del material</label><input className="form-input" value={observationForm.condicion_material} onChange={e => handleObservationChange('condicion_material', e.target.value)} /></div>
              <div className="form-group"><label>Incidencias detectadas</label><textarea className="form-input" rows={2} value={observationForm.incidencias_detectadas} onChange={e => handleObservationChange('incidencias_detectadas', e.target.value)} /></div>
              <div className="form-group"><label>Acciones propuestas</label><textarea className="form-input" rows={2} value={observationForm.acciones_propuestas} onChange={e => handleObservationChange('acciones_propuestas', e.target.value)} /></div>
              <div className="form-group"><label>Etiqueta</label><input className="form-input" value={observationForm.etiqueta} onChange={e => handleObservationChange('etiqueta', e.target.value)} /></div>
              <div className="form-group" style={{ gridColumn: 'span 2' }}><label>Observación general</label><textarea className="form-input" rows={3} value={observationForm.observacion} onChange={e => handleObservationChange('observacion', e.target.value)} /></div>
              <div className="modal-actions" style={{ gridColumn: 'span 2' }}>
                <button type="submit" className="btn btn-secondary">Guardar observación</button>
              </div>
            </form>
            {recepcionObservaciones.length > 0 && (
              <div style={{ marginTop: '1.5rem' }}>
                <h4 style={{ marginBottom: '.75rem' }}>Observaciones previas</h4>
                <div style={{ display: 'grid', gap: '1rem' }}>
                  {recepcionObservaciones.map(obs => (
                    <div key={obs.id} className="card" style={{ padding: '1rem' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', gap: '.5rem' }}>
                        <div><strong>{obs.etiqueta || 'Sin etiqueta'}</strong></div>
                        <div style={{ fontSize: '.8rem', color: '#555' }}>{new Date(obs.fecha).toLocaleString()}</div>
                      </div>
                      <div style={{ margin: '.5rem 0' }}><strong>Autor:</strong> {obs.autor}</div>
                      {obs.condicion_material && <div><strong>Condición:</strong> {obs.condicion_material}</div>}
                      {obs.incidencias_detectadas && <div><strong>Incidencias:</strong> {obs.incidencias_detectadas}</div>}
                      {obs.acciones_propuestas && <div><strong>Acciones:</strong> {obs.acciones_propuestas}</div>}
                      {obs.observacion && <div style={{ marginTop: '.5rem' }}><strong>Notas:</strong> {obs.observacion}</div>}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {recepcionFotos.length > 0 ? (
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem', marginTop: '1rem' }}>
              {recepcionFotos.map(photo => (
                <div key={photo.id} className="card" style={{ padding: '1rem' }}>
                  <img src={`${API_BASE_URL}/${photo.path}`} alt={photo.filename} style={{ width: '100%', height: 160, objectFit: 'cover', borderRadius: 8, marginBottom: '.75rem' }} />
                  <div style={{ marginBottom: '.5rem' }}><strong>{photo.filename}</strong></div>
                  <div style={{ fontSize: '.85rem', color: '#555' }}>Subido: {new Date(photo.created_at).toLocaleString()}</div>
                  <div style={{ display: 'flex', gap: '.5rem', marginTop: '.75rem' }}>
                    <button className="btn btn-danger btn-sm" type="button" onClick={() => handleDeletePhoto(photo.id)}>Eliminar</button>
                    <label className="btn btn-secondary btn-sm" style={{ cursor: 'pointer' }}>
                      Reemplazar
                      <input type="file" accept="image/*" style={{ display: 'none' }} onChange={e => e.target.files?.[0] && handleReplacePhoto(photo.id, e.target.files[0])} />
                    </label>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p style={{ marginTop: '1rem' }}>No hay fotos cargadas para esta recepción.</p>
          )}
        </div>
      )}

      <div className="card" style={{ marginBottom: '1.5rem' }}>
        <h2 style={{ marginBottom: '1rem' }}>Registrar nuevo equipo</h2>
        <form className="form-grid" onSubmit={handleAddEquipo}>
          <div className="form-group"><label>Item</label><input className="form-input" required value={form.num_item} onChange={e => setForm({ ...form, num_item: e.target.value })} /></div>
          <div className="form-group"><label>Serie</label><input className="form-input" value={form.num_serie} onChange={e => setForm({ ...form, num_serie: e.target.value })} /></div>
          <div className="form-group"><label>Hostname</label><input className="form-input" value={form.hostname} onChange={e => setForm({ ...form, hostname: e.target.value })} /></div>
          <div className="form-group"><label>Marca</label><input className="form-input" value={form.marca} onChange={e => setForm({ ...form, marca: e.target.value })} /></div>
          <div className="form-group"><label>Modelo</label><input className="form-input" value={form.modelo} onChange={e => setForm({ ...form, modelo: e.target.value })} /></div>
          <div className="modal-actions" style={{ gridColumn: 'span 2' }}>
            <button type="submit" className="btn btn-primary">Agregar equipo</button>
          </div>
        </form>
      </div>

      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
          <h2>Equipos</h2>
          <div style={{ display: 'flex', gap: '.5rem' }}>
            <button className="btn btn-secondary btn-sm" onClick={handleBulkRecibido} disabled={!selected.length}>Marcar seleccionado como Recibido</button>
            <span className="badge badge-gray">{selected.length} seleccionados</span>
          </div>
        </div>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th><input type="checkbox" onChange={e => setSelected(e.target.checked ? equipos.map(eq => eq.id) : [])} /></th>
                <th>Item</th><th>Serie</th><th>Hostname</th><th>Marca</th><th>Modelo</th><th>Estado</th><th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              {equipos.map(eq => (
                <tr key={eq.id}>
                  <td><input type="checkbox" checked={selected.includes(eq.id)} onChange={e => setSelected(e.target.checked ? [...selected, eq.id] : selected.filter(id => id !== eq.id))} /></td>
                  <td>{eq.num_item}</td>
                  <td><input className="form-input" style={{ minWidth: 120, padding: '.25rem .5rem' }} defaultValue={eq.num_serie || ''} onBlur={e => handleUpdateField(eq, 'num_serie', e.target.value)} /></td>
                  <td>{eq.hostname || '—'}</td>
                  <td>{eq.marca || '—'}</td>
                  <td>{eq.modelo || '—'}</td>
                  <td><span className={`badge badge-${eq.estado_general === 'Recibido' ? 'green' : 'yellow'}`}>{eq.estado_general}</span></td>
                  <td><button className="btn btn-secondary btn-sm" onClick={() => handleUpdateField(eq, 'estado_general', 'Recibido')}>Set Recibido</button></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </>
  )
}
