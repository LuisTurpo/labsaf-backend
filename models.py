from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class Usuario(Base):
    """Tabla de usuarios del sistema"""
    __tablename__ = "usuarios"

    id           = Column(Integer, primary_key=True, index=True)
    username     = Column(String(50), unique=True, index=True, nullable=False)
    nombre       = Column(String(150), nullable=False)
    email        = Column(String(150), unique=True, index=True)
    password     = Column(String(200), nullable=False)  # Guardado con hash bcrypt
    rol          = Column(String(20), default="usuario")  # "admin" o "usuario"
    area         = Column(String(100))
    activo       = Column(Boolean, default=True)
    creado_en    = Column(DateTime(timezone=True), server_default=func.now())

    # Relaciones
    documentos_subidos = relationship("Documento",     back_populates="subido_por_usuario")
    visualizaciones    = relationship("Visualizacion", back_populates="usuario")


class Documento(Base):
    """Tabla de documentos subidos por el admin"""
    __tablename__ = "documentos"

    id           = Column(Integer, primary_key=True, index=True)
    nombre       = Column(String(250), nullable=False)
    categoria    = Column(String(150))
    descripcion  = Column(Text)
    nombre_archivo = Column(String(300))   # Nombre del archivo guardado en disco
    ruta_archivo   = Column(String(500))   # Ruta donde está guardado
    extension      = Column(String(10))
    tamaño         = Column(String(30))
    subido_por     = Column(Integer, ForeignKey("usuarios.id"))
    activo         = Column(Boolean, default=True)
    creado_en      = Column(DateTime(timezone=True), server_default=func.now())

    # Relaciones
    subido_por_usuario = relationship("Usuario",       back_populates="documentos_subidos")
    visualizaciones    = relationship("Visualizacion", back_populates="documento")


class Visualizacion(Base):
    """Tabla que registra quién vio qué documento y cuándo"""
    __tablename__ = "visualizaciones"

    id           = Column(Integer, primary_key=True, index=True)
    usuario_id   = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    documento_id = Column(Integer, ForeignKey("documentos.id"), nullable=False)
    visto_en     = Column(DateTime(timezone=True), server_default=func.now())

    # Relaciones
    usuario   = relationship("Usuario",   back_populates="visualizaciones")
    documento = relationship("Documento", back_populates="visualizaciones")
