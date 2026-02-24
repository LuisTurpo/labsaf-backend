from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models, schemas, security

router = APIRouter()

@router.post("/", response_model=schemas.UsuarioRespuesta)
def crear_usuario(
    datos: schemas.UsuarioCrear,
    db: Session = Depends(get_db),
    admin = Depends(security.solo_admin)  # Solo admin puede crear usuarios
):
    """Crea un nuevo usuario en el sistema"""
    # Verificar que no exista
    if db.query(models.Usuario).filter_by(username=datos.username).first():
        raise HTTPException(status_code=400, detail="El username ya está en uso")

    nuevo = models.Usuario(
        username = datos.username,
        nombre   = datos.nombre,
        email    = datos.email,
        password = security.hash_password(datos.password),
        rol      = datos.rol,
        area     = datos.area,
    )
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo

@router.get("/", response_model=list[schemas.UsuarioRespuesta])
def listar_usuarios(
    db: Session = Depends(get_db),
    admin = Depends(security.solo_admin)
):
    """Lista todos los usuarios (solo admin)"""
    return db.query(models.Usuario).filter_by(activo=True).all()

@router.delete("/{usuario_id}")
def eliminar_usuario(
    usuario_id: int,
    db: Session = Depends(get_db),
    admin = Depends(security.solo_admin)
):
    """Desactiva un usuario (no lo borra físicamente)"""
    usuario = db.query(models.Usuario).filter_by(id=usuario_id).first()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    usuario.activo = False
    db.commit()
    return {"mensaje": "Usuario desactivado correctamente"}
