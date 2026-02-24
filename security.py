from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from database import get_db
import models, os

# Configuración
SECRET_KEY  = os.getenv("SECRET_KEY", "labsaf-clave-secreta-2026")  # Cambiar en producción
ALGORITHM   = "HS256"
TOKEN_HORAS = 8  # El token dura 8 horas

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security    = HTTPBearer()

# ── CONTRASEÑAS ───────────────────────────────────────────
def hash_password(password: str) -> str:
    """Convierte contraseña a hash seguro"""
    return pwd_context.hash(password)

def verificar_password(plain: str, hashed: str) -> bool:
    """Compara contraseña ingresada con el hash guardado"""
    return pwd_context.verify(plain, hashed)

# ── JWT TOKEN ─────────────────────────────────────────────
def crear_token(data: dict) -> str:
    """Crea un token JWT que expira en TOKEN_HORAS horas"""
    payload = data.copy()
    payload["exp"] = datetime.utcnow() + timedelta(hours=TOKEN_HORAS)
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def decodificar_token(token: str) -> dict:
    """Decodifica y valida un token JWT"""
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado"
        )

# ── DEPENDENCIAS FastAPI ──────────────────────────────────
def get_usuario_actual(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> models.Usuario:
    """Extrae el usuario del token en cada request protegido"""
    payload  = decodificar_token(credentials.credentials)
    username = payload.get("sub")
    usuario  = db.query(models.Usuario).filter_by(username=username, activo=True).first()
    if not usuario:
        raise HTTPException(status_code=401, detail="Usuario no encontrado")
    return usuario

def solo_admin(usuario: models.Usuario = Depends(get_usuario_actual)) -> models.Usuario:
    """Verifica que el usuario sea administrador"""
    if usuario.rol != "admin":
        raise HTTPException(status_code=403, detail="Se requiere rol de administrador")
    return usuario
