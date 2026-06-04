import { useEffect, useState } from 'react'
import { fetchAuditLog } from '../services/api'

export default function AuditoriaPage() {
  const [logs, setLogs] = useState([])
  useEffect(() => { fetchAuditLog(100).then(setLogs) }, [])

  return (
    <>
      <div className="page-header"><h1>Auditoría</h1><p>Log de operaciones del sistema</p></div>
      <div className="card">
        <div className="table-wrap">
          <table>
            <thead><tr><th>Fecha</th><th>Usuario</th><th>Acción</th><th>Entidad</th><th>Detalle</th></tr></thead>
            <tbody>{logs.map(l => (
              <tr key={l.id}>
                <td>{l.fecha ? new Date(l.fecha).toLocaleString() : '—'}</td>
                <td>{l.usuario}</td><td>{l.accion}</td><td>{l.entidad} #{l.entidad_id}</td><td>{l.detalle || '—'}</td>
              </tr>
            ))}</tbody>
          </table>
        </div>
      </div>
    </>
  )
}
