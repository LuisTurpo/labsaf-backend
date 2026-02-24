# 🧪 LABSAF — Backend API (PRO-04)

Sistema de Gestión del Personal con Python + FastAPI + SQLite/PostgreSQL

---

## 🚀 Cómo ejecutar en tu computadora (desarrollo local)

### Paso 1 — Instalar Python
Descarga Python 3.11+ desde https://python.org
Verifica con: `python --version`

### Paso 2 — Crear entorno virtual
```bash
# Dentro de la carpeta labsaf-backend:
python -m venv venv

# Activar en Windows:
venv\Scripts\activate

# Activar en Mac/Linux:
source venv/bin/activate
```

### Paso 3 — Instalar dependencias
```bash
pip install -r requirements.txt
```

### Paso 4 — Crear base de datos con usuarios iniciales
```bash
python seed.py
```
Esto crea el archivo `labsaf.db` con los usuarios de prueba.

### Paso 5 — Iniciar el servidor
```bash
uvicorn main:app --reload
```

### Paso 6 — ¡Listo!
- API corriendo en:      http://localhost:8000
- Documentación automática: http://localhost:8000/docs  ← ¡muy útil!
- Documentación alternativa: http://localhost:8000/redoc

---

## 🔐 Usuarios de prueba

| Username  | Contraseña | Rol         |
|-----------|------------|-------------|
| admin     | admin123   | 👑 Admin    |
| jperez    | user123    | 👤 Usuario  |
| msaravia  | user123    | 👤 Usuario  |
| ntorres   | user123    | 👤 Usuario  |

---

## 📡 Endpoints principales

### Autenticación
```
POST /auth/login          → Iniciar sesión, devuelve token JWT
GET  /auth/yo             → Ver datos del usuario actual
```

### Usuarios (solo Admin)
```
GET    /usuarios/         → Listar usuarios
POST   /usuarios/         → Crear usuario
DELETE /usuarios/{id}     → Desactivar usuario
```

### Documentos
```
GET    /documentos/              → Listar documentos (todos los logueados)
POST   /documentos/              → Subir documento (solo Admin)
GET    /documentos/{id}/descargar → Descargar archivo
DELETE /documentos/{id}          → Eliminar (solo Admin)
```

### Visualizaciones
```
POST /visualizaciones/{doc_id}          → Registrar que viste un doc
GET  /visualizaciones/reporte/{doc_id}  → Reporte quién vio/no vio (Admin)
GET  /visualizaciones/mis-vistos/lista  → Mis documentos vistos
```

---

## 🌐 Cómo usar el token JWT

Después de hacer login, el servidor te da un token. Lo usas así:

```javascript
// 1. Login
const res = await fetch("http://localhost:8000/auth/login", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ username: "admin", password: "admin123" })
});
const data = await res.json();
const token = data.access_token;  // Guardar esto

// 2. Usarlo en cada request
const docs = await fetch("http://localhost:8000/documentos/", {
  headers: { "Authorization": `Bearer ${token}` }
});
```

---

## 🚀 Despliegue en producción (Railway)

### Paso 1 — Crear cuenta en Railway
Ve a https://railway.app y regístrate con GitHub
3
### Paso 2 — Subir tu código a GitHub
```bash
git init
git add .
git commit -m "LABSAF Backend inicial"
git push origin main
```

### Paso 3 — Conectar con Railway
- New Project → Deploy from GitHub Repo
- Selecciona tu repositorio

### Paso 4 — Agregar PostgreSQL
- New → Database → PostgreSQL
- Railway te da la URL automáticamente

### Paso 5 — Variables de entorno en Railway
```
DATABASE_URL = postgresql://... (Railway lo pone automático)
SECRET_KEY   = una-clave-muy-secreta-y-larga-2026
```

### Paso 6 — Agregar archivo Procfile
Crea un archivo llamado `Procfile` con:
```
web: uvicorn main:app --host 0.0.0.0 --port $PORT
```

¡Con eso Railway despliega automáticamente!

---

## 📁 Estructura del proyecto

```
labsaf-backend/
│
├── main.py           ← Punto de entrada de la aplicación
├── database.py       ← Conexión a la base de datos
├── models.py         ← Tablas de la BD (Usuario, Documento, Visualizacion)
├── schemas.py        ← Validación de datos (entrada/salida)
├── security.py       ← Hash de contraseñas y tokens JWT
├── seed.py           ← Script para crear datos iniciales
├── requirements.txt  ← Dependencias Python
│
└── routers/
    ├── auth.py           ← Login
    ├── usuarios.py       ← CRUD usuarios
    ├── documentos.py     ← Subir/listar/descargar documentos
    └── visualizaciones.py ← Registrar y reportar visualizaciones
```
