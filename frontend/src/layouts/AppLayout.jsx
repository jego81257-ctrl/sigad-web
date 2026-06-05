import { NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import logo from '../assets/images.jfif'

const NAV = [
  { section: 'Principal' },
  { to: '/dashboard', label: 'Dashboard Ejecutivo', icon: '📊', roles: ['admin','comercial','ejecutivo','readonly'] },
  { to: '/dashboard/operativo', label: 'Dashboard Operativo', icon: '⚙️', roles: ['admin','tecnico','qc','logistica'] },
  { section: 'Comercial' },
  { to: '/clientes', label: 'Clientes', icon: '🏢', roles: ['admin','comercial','ejecutivo','readonly'] },
  { to: '/proyectos', label: 'Proyectos', icon: '📋', roles: ['admin','comercial','ejecutivo','tecnico','qc','logistica','readonly'] },
  { section: 'Producción' },
  { to: '/produccion', label: 'Planilla Producción', icon: '🏭', roles: ['admin','tecnico'] },
  { to: '/recepcion', label: 'Recepción', icon: '📥', roles: ['admin','comercial','ejecutivo','tecnico','logistica'] },
  { to: '/equipos', label: 'Buscar Equipos', icon: '💻', roles: ['admin','tecnico','qc','logistica','readonly'] },
  { to: '/configuracion', label: 'Config. Masiva', icon: '🔧', roles: ['admin','tecnico'] },
  { section: 'Calidad' },
  { to: '/qc', label: 'Control Calidad', icon: '✅', roles: ['admin','qc','tecnico'] },
  { to: '/no-conformidades', label: 'No Conformidades', icon: '⚠️', roles: ['admin','qc','tecnico','readonly'] },
  { section: 'Logística' },
  { to: '/despachos', label: 'Despachos', icon: '🚚', roles: ['admin','logistica','comercial','ejecutivo','readonly'] },
  { to: '/actas', label: 'Actas', icon: '📄', roles: ['admin','logistica','comercial','ejecutivo','readonly'] },
  { section: 'Inventario' },
  { to: '/inventario', label: 'Insumos', icon: '📦', roles: ['admin','tecnico','readonly'] },
  { to: '/compatibilidad', label: 'Compatibilidad HW', icon: '🔩', roles: ['admin','tecnico','comercial','ejecutivo'] },
  { section: 'Analítica' },
  { to: '/reportes', label: 'Reportes', icon: '📈', roles: ['admin','comercial','ejecutivo','readonly','qc'] },
  { section: 'Admin' },
  { to: '/usuarios', label: 'Usuarios', icon: '👤', roles: ['admin'] },
  { to: '/auditoria', label: 'Auditoría', icon: '🔍', roles: ['admin','readonly'] },
  { to: '/gobierno', label: 'Gobierno', icon: '📚', roles: ['admin','tecnico','readonly'] },
]

export default function AppLayout({ children }) {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const visibleNav = NAV.filter(item => {
    if (!item.to) return true
    if (!user) return false
    if (user.rol === 'admin') return true
    return item.roles?.includes(user.rol)
  })

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="sidebar-brand">
          <div className="brand-logo">
            <img src={logo} alt="MPS Mayorista" />
            <div>
              <h1>MPS Mayorista</h1>
              <span>SIGAD OS · Centro TI</span>
            </div>
          </div>
        </div>
        <nav className="sidebar-nav">
          {visibleNav.map((item, i) =>
            item.section ? (
              <div key={i} className="nav-section">{item.section}</div>
            ) : (
              <NavLink key={item.to} to={item.to} className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}>
                <span>{item.icon}</span> {item.label}
              </NavLink>
            )
          )}
        </nav>
      </aside>
      <div className="main-content">
        <header className="topbar">
          <div />
          <div className="user-menu">
            <div className="user-avatar">{user?.nombre?.[0] || 'U'}</div>
            <div>
              <div style={{ fontSize: '.875rem', fontWeight: 600 }}>{user?.nombre}</div>
              <div style={{ fontSize: '.75rem', color: 'var(--text-muted)' }}>{user?.rol}</div>
            </div>
            <button className="btn btn-secondary btn-sm" onClick={() => { logout(); navigate('/login') }}>
              Salir
            </button>
          </div>
        </header>
        <main className="page">{children}</main>
      </div>
    </div>
  )
}
