from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os

from app.core.bootstrap import init_database, seed_default_admin
from app.routers import (
    auth, requerimientos, lotes, qc, despachos, inventario, reportes,
    compatibilidad, actas, clientes, produccion, configuracion,
    equipos, no_conformidades, recepcion, gobierno,
)

os.makedirs("uploads", exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_database()
    await seed_default_admin()
    for folder in ["uploads/firmas", "uploads/fotos_qc", "uploads/actas", "uploads/actas_qc", "uploads/recepciones"]:
        os.makedirs(folder, exist_ok=True)
    yield


app = FastAPI(
    title="SIGAD OS API",
    description="Centro de Servicios Tecnológicos — API REST",
    version="3.0.0",
    lifespan=lifespan,
)

origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

app.include_router(auth.router, prefix="/api/auth", tags=["Autenticación"])
app.include_router(clientes.router, prefix="/api/clientes", tags=["Clientes"])
app.include_router(requerimientos.router, prefix="/api/requerimientos", tags=["Proyectos"])
app.include_router(lotes.router, prefix="/api/lotes", tags=["Lotes"])
app.include_router(equipos.router, prefix="/api/equipos", tags=["Equipos"])
app.include_router(produccion.router, prefix="/api/produccion", tags=["Producción"])
app.include_router(configuracion.router, prefix="/api/configuracion", tags=["Configuración Masiva"])
app.include_router(qc.router, prefix="/api/qc", tags=["Control de Calidad"])
app.include_router(no_conformidades.router, prefix="/api/no-conformidades", tags=["No Conformidades"])
app.include_router(despachos.router, prefix="/api/despachos", tags=["Despachos"])
app.include_router(inventario.router, prefix="/api/inventario", tags=["Inventario"])
app.include_router(reportes.router, prefix="/api/reportes", tags=["Reportes"])
app.include_router(compatibilidad.router, prefix="/api/compatibilidad", tags=["Compatibilidad"])
app.include_router(actas.router, prefix="/api/actas", tags=["Actas"])
app.include_router(recepcion.router, prefix="/api/recepcion", tags=["Recepción"])
app.include_router(gobierno.router, prefix="/api/gobierno", tags=["Gobierno"])


@app.get("/")
async def root():
    return RedirectResponse(url="/docs")


@app.get("/api/health")
async def health():
    return {"status": "ok", "version": "3.0.0", "app": "SIGAD OS"}
