import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider } from './context/AuthContext'
import AppLayout from './layouts/AppLayout'
import ProtectedRoute from './components/ProtectedRoute'
import LoginPage from './pages/LoginPage'
import DashboardPage from './pages/DashboardPage'
import DashboardOperativoPage from './pages/DashboardOperativoPage'
import ProyectosPage from './pages/ProyectosPage'
import ProyectoDetailPage from './pages/ProyectoDetailPage'
import ClientesPage from './pages/ClientesPage'
import ProduccionPage from './pages/ProduccionPage'
import EquipoDetailPage from './pages/EquipoDetailPage'
import ConfiguracionPage from './pages/ConfiguracionPage'
import QCPage from './pages/QCPage'
import NoConformidadesPage from './pages/NoConformidadesPage'
import DespachosPage from './pages/DespachosPage'
import ActasPage from './pages/ActasPage'
import InventarioPage from './pages/InventarioPage'
import CompatibilidadPage from './pages/CompatibilidadPage'
import ReportesPage from './pages/ReportesPage'
import RecepcionPage from './pages/RecepcionPage'
import RecepcionDetailPage from './pages/RecepcionDetailPage'
import UsuariosPage from './pages/UsuariosPage'
import AuditoriaPage from './pages/AuditoriaPage'
import GobiernoPage from './pages/GobiernoPage'
import NotFoundPage from './pages/NotFoundPage'

function LayoutRoute({ children, roles }) {
  return (
    <ProtectedRoute roles={roles}>
      <AppLayout>{children}</AppLayout>
    </ProtectedRoute>
  )
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="/dashboard" element={<LayoutRoute><DashboardPage /></LayoutRoute>} />
          <Route path="/dashboard/operativo" element={<LayoutRoute><DashboardOperativoPage /></LayoutRoute>} />
          <Route path="/proyectos" element={<LayoutRoute><ProyectosPage /></LayoutRoute>} />
          <Route path="/proyectos/:id" element={<LayoutRoute><ProyectoDetailPage /></LayoutRoute>} />
          <Route path="/recepcion" element={<LayoutRoute roles={["admin", "comercial", "tecnico", "qc", "logistica", "readonly"]}><RecepcionPage /></LayoutRoute>} />
          <Route path="/recepcion/:id" element={<LayoutRoute roles={["admin", "comercial", "tecnico", "qc", "logistica", "readonly"]}><RecepcionDetailPage /></LayoutRoute>} />
          <Route path="/clientes" element={<LayoutRoute><ClientesPage /></LayoutRoute>} />
          <Route path="/produccion" element={<LayoutRoute><ProduccionPage /></LayoutRoute>} />
          <Route path="/equipos" element={<LayoutRoute><EquipoDetailPage /></LayoutRoute>} />
          <Route path="/equipos/:id" element={<LayoutRoute><EquipoDetailPage /></LayoutRoute>} />
          <Route path="/configuracion" element={<LayoutRoute><ConfiguracionPage /></LayoutRoute>} />
          <Route path="/qc" element={<LayoutRoute><QCPage /></LayoutRoute>} />
          <Route path="/no-conformidades" element={<LayoutRoute><NoConformidadesPage /></LayoutRoute>} />
          <Route path="/despachos" element={<LayoutRoute><DespachosPage /></LayoutRoute>} />
          <Route path="/actas" element={<LayoutRoute><ActasPage /></LayoutRoute>} />
          <Route path="/inventario" element={<LayoutRoute><InventarioPage /></LayoutRoute>} />
          <Route path="/compatibilidad" element={<LayoutRoute><CompatibilidadPage /></LayoutRoute>} />
          <Route path="/reportes" element={<LayoutRoute><ReportesPage /></LayoutRoute>} />
          <Route path="/usuarios" element={<LayoutRoute><UsuariosPage /></LayoutRoute>} />
          <Route path="/auditoria" element={<LayoutRoute><AuditoriaPage /></LayoutRoute>} />
          <Route path="/gobierno" element={<LayoutRoute><GobiernoPage /></LayoutRoute>} />
          <Route path="/requerimientos" element={<Navigate to="/proyectos" replace />} />
          <Route path="*" element={<NotFoundPage />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}
