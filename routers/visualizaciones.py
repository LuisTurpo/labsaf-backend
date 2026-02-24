from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import models, schemas, security

router = APIRouter()

@router.post("/{doc_id}")
def registrar_visualizacion(
    doc_id:  int,
    db:      Session = Depends(get_db),
    usuario          = Depends(security.get_usuario_actual)
):
    """
    Registra que el usuario vio un documento.
    Si ya lo vio antes, no crea un registro duplicado.
    """
    # Verificar que el documento existe
    doc = db.query(models.Documento).filter_by(id=doc_id, activo=True).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Documento no encontrado")

    # Verificar si ya lo vio
    ya_vio = db.query(models.Visualizacion).filter_by(
        usuario_id=usuario.id,
        documento_id=doc_id
    ).first()

    if ya_vio:
        return {"mensaje": "Ya habías visto este documento", "primera_vez": False}

    # Registrar visualización
    vista = models.Visualizacion(
        usuario_id   = usuario.id,
        documento_id = doc_id,
    )
    db.add(vista)
    db.commit()
    return {"mensaje": "Visualización registrada", "primera_vez": True}

@router.get("/reporte/{doc_id}", response_model=schemas.ReporteDocumento)
def reporte_documento(
    doc_id: int,
    db:     Session = Depends(get_db),
    admin           = Depends(security.solo_admin)  # Solo admin ve reportes
):
    """
    Devuelve reporte completo de quién vio / no vio un documento.
    Solo accesible para administradores.
    """
    doc = db.query(models.Documento).filter_by(id=doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Documento no encontrado")

    # Todos los usuarios (no admin)
    usuarios = db.query(models.Usuario).filter_by(rol="usuario", activo=True).all()
    vistas   = db.query(models.Visualizacion).filter_by(documento_id=doc_id).all()
    vistos_por = {v.usuario_id: v.visto_en for v in vistas}

    detalle = [
        schemas.UsuarioVistaInfo(
            usuario_id = u.id,
            username   = u.username,
            nombre     = u.nombre,
            area       = u.area,
            vio        = u.id in vistos_por,
            visto_en   = vistos_por.get(u.id),
        )
        for u in usuarios
    ]

    vieron = [d for d in detalle if d.vio]
    pct    = (len(vieron) / len(usuarios) * 100) if usuarios else 0

    return schemas.ReporteDocumento(
        documento_id      = doc.id,
        documento_nombre  = doc.nombre,
        total_usuarios    = len(usuarios),
        total_vieron      = len(vieron),
        total_no_vieron   = len(usuarios) - len(vieron),
        porcentaje        = round(pct, 1),
        detalle           = detalle,
    )

@router.get("/mis-vistos/lista")
def mis_documentos_vistos(
    db:      Session = Depends(get_db),
    usuario          = Depends(security.get_usuario_actual)
):
    """Devuelve lista de documentos que el usuario actual ha visto"""
    vistas = db.query(models.Visualizacion).filter_by(
        usuario_id=usuario.id
    ).order_by(models.Visualizacion.visto_en.desc()).all()

    resultado = []
    for v in vistas:
        doc = db.query(models.Documento).filter_by(id=v.documento_id, activo=True).first()
        if doc:
            resultado.append({
                "documento_id":   doc.id,
                "nombre":         doc.nombre,
                "categoria":      doc.categoria,
                "extension":      doc.extension,
                "visto_en":       v.visto_en,
            })
    return resultado
