from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from database import get_db
import models, schemas, security
import os, shutil, uuid

router = APIRouter()

UPLOAD_DIR = "archivos"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/", response_model=schemas.DocumentoRespuesta)
async def subir_documento(
    nombre:      str        = Form(...),
    categoria:   str        = Form(None),
    descripcion: str        = Form(None),
    archivo:     UploadFile = File(...),
    db:          Session    = Depends(get_db),
    admin                   = Depends(security.solo_admin)
):
    """Sube un documento al servidor. Solo admin."""
    ext           = archivo.filename.split(".")[-1].lower()
    nombre_unico  = f"{uuid.uuid4()}.{ext}"
    ruta_completa = os.path.join(UPLOAD_DIR, nombre_unico)

    with open(ruta_completa, "wb") as f:
        shutil.copyfileobj(archivo.file, f)

    tamaño_bytes = os.path.getsize(ruta_completa)
    tamaño_str   = (
        f"{tamaño_bytes/1024:.0f} KB"
        if tamaño_bytes < 1024*1024
        else f"{tamaño_bytes/1024/1024:.1f} MB"
    )

    doc = models.Documento(
        nombre         = nombre,
        categoria      = categoria,
        descripcion    = descripcion,
        nombre_archivo = archivo.filename,
        ruta_archivo   = ruta_completa,
        extension      = ext,
        tamaño         = tamaño_str,
        subido_por     = admin.id,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


@router.get("/", response_model=list[schemas.DocumentoRespuesta])
def listar_documentos(
    db:      Session = Depends(get_db),
    usuario          = Depends(security.get_usuario_actual)
):
    """Lista todos los documentos activos."""
    docs = db.query(models.Documento).filter_by(activo=True).order_by(
        models.Documento.creado_en.desc()
    ).all()
    for doc in docs:
        doc.total_vistos = db.query(models.Visualizacion).filter_by(
            documento_id=doc.id
        ).count()
    return docs


@router.get("/{doc_id}/descargar")
def descargar_documento(
    doc_id: int,
    token:  str     = Query(..., description="Token JWT pasado como query param"),
    db:     Session = Depends(get_db)
):
    """
    Descarga el archivo de un documento.
    El token se valida como query parameter porque los navegadores
    no pueden mandar headers Authorization en enlaces <a href>.
    """
    # Validar token manualmente
    try:
        payload  = security.decodificar_token(token)
        username = payload.get("sub")
        usuario  = db.query(models.Usuario).filter_by(username=username, activo=True).first()
        if not usuario:
            raise HTTPException(status_code=401, detail="Usuario no válido")
    except Exception:
        raise HTTPException(status_code=401, detail="Token inválido o expirado")

    # Buscar documento
    doc = db.query(models.Documento).filter_by(id=doc_id, activo=True).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Documento no encontrado")
    if not os.path.exists(doc.ruta_archivo):
        raise HTTPException(status_code=404, detail="Archivo no encontrado en el servidor")

    return FileResponse(
        path      = doc.ruta_archivo,
        filename  = doc.nombre_archivo,
        media_type= "application/octet-stream"
    )


@router.delete("/{doc_id}")
def eliminar_documento(
    doc_id: int,
    db:     Session = Depends(get_db),
    admin           = Depends(security.solo_admin)
):
    """Desactiva un documento."""
    doc = db.query(models.Documento).filter_by(id=doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Documento no encontrado")
    doc.activo = False
    db.commit()
    return {"mensaje": "Documento eliminado correctamente"}