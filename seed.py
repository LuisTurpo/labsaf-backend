"""
Script para inicializar la base de datos con datos de prueba.
Ejecutar UNA SOLA VEZ: python seed.py
"""
from database import SessionLocal, engine, Base
import models, security

Base.metadata.create_all(bind=engine)
db = SessionLocal()

# Crear usuarios iniciales
usuarios_iniciales = [
    {
        "username": "admin",
        "nombre":   "Administrador LABSAF",
        "email":    "admin@labsaf.gob.pe",
        "password": "admin123",
        "rol":      "admin",
        "area":     "Dirección"
    },
    {
        "username": "jperez",
        "nombre":   "Ing. José Pérez",
        "email":    "jperez@labsaf.gob.pe",
        "password": "user123",
        "rol":      "usuario",
        "area":     "Área Técnica"
    },
    {
        "username": "msaravia",
        "nombre":   "Ing. María Saravia",
        "email":    "msaravia@labsaf.gob.pe",
        "password": "user123",
        "rol":      "usuario",
        "area":     "Área Técnica"
    },
    {
        "username": "ntorres",
        "nombre":   "Bach. Nadia Torres",
        "email":    "ntorres@labsaf.gob.pe",
        "password": "user123",
        "rol":      "usuario",
        "area":     "Laboratorio"
    },
]

for u in usuarios_iniciales:
    existe = db.query(models.Usuario).filter_by(username=u["username"]).first()
    if not existe:
        nuevo = models.Usuario(
            username = u["username"],
            nombre   = u["nombre"],
            email    = u["email"],
            password = security.hash_password(u["password"]),
            rol      = u["rol"],
            area     = u["area"],
        )
        db.add(nuevo)
        print(f"✅ Usuario creado: {u['username']}")
    else:
        print(f"⚠️  Ya existe: {u['username']}")

db.commit()
db.close()
print("\n🎉 Base de datos inicializada correctamente")
