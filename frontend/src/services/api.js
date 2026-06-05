// En dev, Vite hace proxy de /api → backend; cadena vacía usa el mismo origen
const API_BASE_URL = import.meta.env.VITE_API_URL ?? ''

function getToken() {
  return localStorage.getItem('sigad_token')
}

function getUser() {
  try {
    return JSON.parse(localStorage.getItem('sigad_user') || 'null')
  } catch {
    return null
  }
}

export function setAuth(token, user) {
  localStorage.setItem('sigad_token', token)
  localStorage.setItem('sigad_user', JSON.stringify(user))
}

export function clearAuth() {
  localStorage.removeItem('sigad_token')
  localStorage.removeItem('sigad_user')
}

export function isAuthenticated() {
  return !!getToken()
}

async function handleResponse(response) {
  if (response.status === 401) {
    clearAuth()
    window.location.href = '/login'
    throw new Error('Sesión expirada')
  }
  if (!response.ok) {
    const body = await response.json().catch(() => ({}))
    throw new Error(body.detail || body.message || response.statusText || 'Error en la petición')
  }
  if (response.status === 204) return null
  return response.json().catch(() => null)
}

async function apiRequest(path, options = {}) {
  const token = getToken()
  const headers = { ...(options.headers || {}) }
  if (!(options.body instanceof FormData)) {
    headers['Content-Type'] = headers['Content-Type'] || 'application/json'
  }
  if (token) headers.Authorization = `Bearer ${token}`

  const response = await fetch(`${API_BASE_URL}${path}`, { ...options, headers })
  return handleResponse(response)
}

// Auth
export const login = (payload) => apiRequest('/api/auth/login', { method: 'POST', body: JSON.stringify(payload) })
export const fetchMe = () => apiRequest('/api/auth/me')
export const fetchUsuarios = () => apiRequest('/api/auth/usuarios')
export const registerUser = (payload) => apiRequest('/api/auth/register', { method: 'POST', body: JSON.stringify(payload) })

// Dashboard & Reportes
export const fetchDashboard = () => apiRequest('/api/reportes/dashboard')
export const fetchDashboardEjecutivo = () => apiRequest('/api/reportes/dashboard-ejecutivo')
export const fetchDashboardOperativo = () => apiRequest('/api/reportes/dashboard-operativo')
export const fetchAuditLog = (limit = 50) => apiRequest(`/api/reportes/audit-log?limit=${limit}`)
export const fetchRendimientoTecnicos = () => apiRequest('/api/reportes/rendimiento-tecnicos')
export const fetchProyectosRiesgo = () => apiRequest('/api/reportes/proyectos-riesgo')
export const fetchEquiposPorMes = () => apiRequest('/api/reportes/equipos-por-mes')
export const fetchErroresRetrabajos = () => apiRequest('/api/reportes/errores-retrabajos')
export const fetchInventarioEstado = () => apiRequest('/api/reportes/inventario-estado')
export const exportReporte = (tipo) => {
  const token = getToken()
  return fetch(`${API_BASE_URL}/api/reportes/export/${tipo}`, {
    headers: { Authorization: `Bearer ${token}` },
  }).then(r => r.blob())
}

// Clientes
export const fetchClientes = () => apiRequest('/api/clientes/')
export const createCliente = (payload) => apiRequest('/api/clientes/', { method: 'POST', body: JSON.stringify(payload) })

// Proyectos / Requerimientos
export const fetchRequerimientos = (params = {}) => {
  const qs = new URLSearchParams(params).toString()
  return apiRequest(`/api/requerimientos/${qs ? '?' + qs : ''}`)
}
export const fetchRequerimiento = (id) => apiRequest(`/api/requerimientos/${id}`)
export const createRequerimiento = (payload) => apiRequest('/api/requerimientos/', { method: 'POST', body: JSON.stringify(payload) })
export const updateRequerimiento = (id, payload) => apiRequest(`/api/requerimientos/${id}`, { method: 'PATCH', body: JSON.stringify(payload) })
export const deleteRequerimiento = (id) => apiRequest(`/api/requerimientos/${id}`, { method: 'DELETE' })

// Lotes / Equipos
export const fetchEquiposLote = (idReq) => apiRequest(`/api/lotes/${idReq}/equipos`)
export const createEquipo = (idReq, payload) => apiRequest(`/api/lotes/${idReq}/equipos`, { method: 'POST', body: JSON.stringify(payload) })
export const fetchRecepcionesPorReq = (idReq) => apiRequest(`/api/recepcion/requerimiento/${idReq}`)
export const createRecepcion = (payload) => apiRequest('/api/recepcion/', { method: 'POST', body: JSON.stringify(payload) })
export const fetchRecepcionFotos = (recepcionId) => apiRequest(`/api/recepcion/${recepcionId}/fotos`)
export const uploadRecepcionFotos = (recepcionId, files) => {
  const formData = new FormData()
  files.forEach(file => formData.append('fotos', file))
  return apiRequest(`/api/recepcion/${recepcionId}/fotos`, { method: 'POST', body: formData, headers: {} })
}
export const replaceRecepcionFoto = (fotoId, file) => {
  const formData = new FormData()
  formData.append('foto', file)
  return apiRequest(`/api/recepcion/fotos/${fotoId}`, { method: 'PUT', body: formData, headers: {} })
}
export const deleteRecepcionFoto = (fotoId) => apiRequest(`/api/recepcion/fotos/${fotoId}`, { method: 'DELETE' })
export const fetchRecepcionObservaciones = (recepcionId) => apiRequest(`/api/recepcion/${recepcionId}/observaciones`)
export const createRecepcionObservacion = (recepcionId, payload) => apiRequest(`/api/recepcion/${recepcionId}/observaciones`, { method: 'POST', body: JSON.stringify(payload) })
export const updateEquipo = (id, payload) => apiRequest(`/api/lotes/equipos/${id}`, { method: 'PATCH', body: JSON.stringify(payload) })
export const bulkUpdateEquipos = (payload) => apiRequest('/api/lotes/equipos/bulk-update', { method: 'POST', body: JSON.stringify(payload) })
export const exportLoteExcel = (idReq) => {
  const token = getToken()
  return fetch(`${API_BASE_URL}/api/lotes/${idReq}/export/xlsx`, {
    headers: { Authorization: `Bearer ${token}` },
  }).then(r => r.blob())
}
export const buscarEquipos = (q) => apiRequest(`/api/equipos/buscar?q=${encodeURIComponent(q)}`)
export const fetchHistorialEquipo = (id) => apiRequest(`/api/equipos/${id}/historial`)

// Producción
export const fetchProduccion = (params = {}) => {
  const qs = new URLSearchParams(params).toString()
  return apiRequest(`/api/produccion/${qs ? '?' + qs : ''}`)
}
export const createProduccion = (payload) => apiRequest('/api/produccion/', { method: 'POST', body: JSON.stringify(payload) })

// Configuración
export const fetchImagenes = () => apiRequest('/api/configuracion/imagenes')
export const createImagen = (payload) => apiRequest('/api/configuracion/imagenes', { method: 'POST', body: JSON.stringify(payload) })
export const fetchConfigProyecto = (idReq) => apiRequest(`/api/configuracion/proyecto/${idReq}`)
export const createConfig = (payload) => apiRequest('/api/configuracion/proyecto', { method: 'POST', body: JSON.stringify(payload) })

// QC
export const fetchChecklist = (equipoId) => apiRequest(`/api/qc/equipo/${equipoId}`)
export const createChecklist = (payload) => apiRequest('/api/qc/', { method: 'POST', body: JSON.stringify(payload) })
export const uploadFirmaQC = (qcId, file) => {
  const fd = new FormData()
  fd.append('firma', file)
  return apiRequest(`/api/qc/${qcId}/firma`, { method: 'POST', body: fd, headers: {} })
}

// No conformidades
export const fetchNoConformidades = (params = {}) => {
  const qs = new URLSearchParams(params).toString()
  return apiRequest(`/api/no-conformidades/${qs ? '?' + qs : ''}`)
}
export const createNoConformidad = (payload) => apiRequest('/api/no-conformidades/', { method: 'POST', body: JSON.stringify(payload) })

// Despachos
export const fetchDespachos = () => apiRequest('/api/despachos/')
export const createDespacho = (payload) => apiRequest('/api/despachos/', { method: 'POST', body: JSON.stringify(payload) })
export const updateDespachoEstado = (id, estado) => apiRequest(`/api/despachos/${id}/estado?estado=${encodeURIComponent(estado)}`, { method: 'PATCH' })

// Inventario
export const fetchInsumos = () => apiRequest('/api/inventario/')
export const createInsumo = (payload) => apiRequest('/api/inventario/', { method: 'POST', body: JSON.stringify(payload) })
export const registrarMovimiento = (payload) => apiRequest('/api/inventario/movimiento', { method: 'POST', body: JSON.stringify(payload) })
export const fetchAlertasStock = () => apiRequest('/api/inventario/alertas')

// Compatibilidad
export const fetchCompatibilidad = () => apiRequest('/api/compatibilidad/')
export const validarCompatibilidad = (payload) => apiRequest('/api/compatibilidad/validar', { method: 'POST', body: JSON.stringify(payload) })

// Actas
export const fetchActas = (idReq) => apiRequest(`/api/actas/${idReq}`)
export const createActa = (payload) => apiRequest('/api/actas/', { method: 'POST', body: JSON.stringify(payload) })

// Gobierno
export const fetchDocumentos = () => apiRequest('/api/gobierno/documentos')
export const createDocumento = (payload) => apiRequest('/api/gobierno/documentos', { method: 'POST', body: JSON.stringify(payload) })
export const fetchBitacoras = () => apiRequest('/api/gobierno/bitacoras')
export const createBitacora = (payload) => apiRequest('/api/gobierno/bitacoras', { method: 'POST', body: JSON.stringify(payload) })

export { getUser, getToken, API_BASE_URL }
