from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models, schemas, security

router = APIRouter()

@router.post("/login", response_model=schemas.TokenRespuesta)
def login(datos: schemas.LoginRequest, db: Session = Depends(get_db)):
    """
    Inicia sesión y devuelve un token JWT.
    El frontend guarda este token y lo manda en cada request.
    """
    # Buscar usuario
    usuario = db.query(models.Usuario).filter_by(
        username=datos.username,
        activo=True
    ).first()

    # Verificar contraseña
    if not usuario or not security.verificar_password(datos.password, usuario.password):
        raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")

    # Crear token
    token = security.crear_token({"sub": usuario.username, "rol": usuario.rol})

    return {
        "access_token": token,
        "token_type": "bearer",
        "usuario": usuario
    }

@router.get("/yo", response_model=schemas.UsuarioRespuesta)
def obtener_yo(usuario_actual = Depends(security.get_usuario_actual)):
    """Devuelve info del usuario autenticado (útil para verificar sesión)"""
    return usuario_actual
