import { Link, useNavigate } from 'react-router-dom'

export default function NavBar() {
  const navigate = useNavigate()
  const token = localStorage.getItem('sigad_token')
  const user = token ? JSON.parse(localStorage.getItem('sigad_user') || '{}') : null

  const logout = () => {
    localStorage.removeItem('sigad_token')
    localStorage.removeItem('sigad_user')
    navigate('/login')
  }

  return (
    <header className="app-header">
      <div className="brand">
        <Link to="/dashboard">SIGAD Web</Link>
      </div>
      <nav>
        {token ? (
          <>
            <Link to="/dashboard">Dashboard</Link>
            <Link to="/requerimientos">Requerimientos</Link>
            <button type="button" onClick={logout}>Cerrar sesión</button>
          </>
        ) : (
          <Link to="/login">Iniciar sesión</Link>
        )}
      </nav>
      {user?.username && <div className="user-info">{user.username}</div>}
    </header>
  )
}
