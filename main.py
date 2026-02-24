from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from routers import auth, documentos, usuarios, visualizaciones

# Crear tablas en la base de datos
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="LABSAF - Sistema de Gestión del Personal",
    description="API para el sistema PRO-04 del LABSAF",
    version="1.0.0"
)

# Permitir conexiones desde el frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción: pon solo tu dominio
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar rutas
app.include_router(auth.router,            prefix="/auth",           tags=["Autenticación"])
app.include_router(usuarios.router,        prefix="/usuarios",       tags=["Usuarios"])
app.include_router(documentos.router,      prefix="/documentos",     tags=["Documentos"])
app.include_router(visualizaciones.router, prefix="/visualizaciones",tags=["Visualizaciones"])

@app.get("/")
def root():
    return {"mensaje": "API LABSAF funcionando ✅", "version": "1.0.0"}
