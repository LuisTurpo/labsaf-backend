from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

# ── USUARIO ──────────────────────────────────────────────
class UsuarioBase(BaseModel):
    username: str
    nombre:   str
    email:    Optional[str] = None
    rol:      str = "usuario"
    area:     Optional[str] = None

class UsuarioCrear(UsuarioBase):
    password: str  # Se recibirá en texto plano, se guardará con hash

class UsuarioRespuesta(UsuarioBase):
    id:        int
    activo:    bool
    creado_en: datetime

    class Config:
        from_attributes = True

# ── AUTH ─────────────────────────────────────────────────
class LoginRequest(BaseModel):
    username: str
    password: str

class TokenRespuesta(BaseModel):
    access_token: str
    token_type:   str = "bearer"
    usuario:      UsuarioRespuesta

# ── DOCUMENTO ─────────────────────────────────────────────
class DocumentoBase(BaseModel):
    nombre:      str
    categoria:   Optional[str] = None
    descripcion: Optional[str] = None

class DocumentoRespuesta(DocumentoBase):
    id:             int
    extension:      Optional[str]
    tamaño:         Optional[str]
    subido_por:     int
    creado_en:      datetime
    total_vistos:   int = 0   # Campo calculado

    class Config:
        from_attributes = True

# ── VISUALIZACIÓN ─────────────────────────────────────────
class VisualizacionRespuesta(BaseModel):
    id:           int
    usuario_id:   int
    documento_id: int
    visto_en:     datetime
    usuario_nombre: Optional[str] = None

    class Config:
        from_attributes = True

# ── REPORTE (Admin: quién vio / no vio) ──────────────────
class UsuarioVistaInfo(BaseModel):
    usuario_id:   int
    username:     str
    nombre:       str
    area:         Optional[str]
    vio:          bool
    visto_en:     Optional[datetime] = None

class ReporteDocumento(BaseModel):
    documento_id:   int
    documento_nombre: str
    total_usuarios: int
    total_vieron:   int
    total_no_vieron: int
    porcentaje:     float
    detalle:        list[UsuarioVistaInfo]
