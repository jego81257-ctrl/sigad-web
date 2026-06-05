import { useEffect, useState } from 'react'
import { fetchRequerimientos } from '../services/api'

export default function RequerimientosPage() {
  const [requerimientos, setRequerimientos] = useState([])
  const [error, setError] = useState('')

  useEffect(() => {
    fetchRequerimientos()
      .then(setRequerimientos)
      .catch(() => setError('No se pudieron cargar los requerimientos'))
  }, [])

  return (
    <section className="content">
      <div className="page-title">
        <h1>Requerimientos</h1>
        <p>Listado de requerimientos y estado de los lotes asociados.</p>
      </div>

      {error && <div className="alert">{error}</div>}

      <div className="table-container">
        <table>
          <thead>
            <tr>
              <th>Código</th>
              <th>Cliente</th>
              <th>Modelo</th>
              <th>Cantidad</th>
              <th>Estado</th>
              <th>Equipos</th>
              <th>OK</th>
            </tr>
          </thead>
          <tbody>
            {requerimientos.map((req) => (
              <tr key={req.id_req}>
                <td>{req.id_req}</td>
                <td>{req.cliente}</td>
                <td>{req.modelo}</td>
                <td>{req.cantidad}</td>
                <td>{req.estado}</td>
                <td>{req.equipos_count}</td>
                <td>{req.equipos_ok}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}
