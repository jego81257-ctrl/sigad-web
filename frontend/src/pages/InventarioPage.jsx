import { useEffect, useState } from 'react'
import { fetchInsumos, createInsumo, registrarMovimiento, fetchAlertasStock } from '../services/api'

export default function InventarioPage() {
  const [items, setItems] = useState([])
  const [alertas, setAlertas] = useState([])

  const load = () => { fetchInsumos().then(setItems); fetchAlertasStock().then(setAlertas).catch(() => {}) }
  useEffect(() => { load() }, [])

  const movimiento = async (insumo_id, tipo) => {
    const cantidad = +prompt(`Cantidad a ${tipo}:`)
    if (!cantidad) return
    await registrarMovimiento({ insumo_id, tipo, cantidad, motivo: `${tipo} manual` })
    load()
  }

  return (
    <>
      <div className="page-header"><h1>Inventario de Insumos</h1><p>RAM, SSD, etiquetas y consumibles</p></div>
      {alertas.length > 0 && (
        <div className="alert alert-error">{alertas.length} insumo(s) bajo stock mínimo</div>
      )}
      <div className="card">
        <div className="table-wrap">
          <table>
            <thead><tr><th>Insumo</th><th>Categoría</th><th>Stock</th><th>Mínimo</th><th>Acciones</th></tr></thead>
            <tbody>{items.map(i => (
              <tr key={i.id}>
                <td>{i.nombre}</td><td>{i.categoria}</td>
                <td style={{ color: i.alerta_bajo_stock ? 'var(--danger)' : 'inherit' }}>{i.stock_actual} {i.unidad}</td>
                <td>{i.stock_minimo}</td>
                <td>
                  <button className="btn btn-secondary btn-sm" onClick={() => movimiento(i.id, 'entrada')}>+ Entrada</button>
                  <button className="btn btn-secondary btn-sm" onClick={() => movimiento(i.id, 'salida')} style={{ marginLeft: '.35rem' }}>- Salida</button>
                </td>
              </tr>
            ))}</tbody>
          </table>
        </div>
      </div>
    </>
  )
}
