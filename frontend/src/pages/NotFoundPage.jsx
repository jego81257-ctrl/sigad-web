import { Link } from 'react-router-dom'

export default function NotFoundPage() {
  return (
    <div className="page" style={{ textAlign: 'center', paddingTop: '4rem' }}>
      <h1>404</h1>
      <p style={{ color: 'var(--text-muted)', margin: '1rem 0' }}>Página no encontrada</p>
      <Link to="/dashboard" className="btn btn-primary">Volver al inicio</Link>
    </div>
  )
}
