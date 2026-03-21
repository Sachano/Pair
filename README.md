# 🎰 Sistema de Predicción Lotería Táchira v2.1

Sistema mejorado, seguro y optimizado para predicción de lotería. Compatible con n8n y PostgreSQL.

## 📁 Estructura del Proyecto

```
PAIR/
├── api.py                 # Servidor API REST (para n8n)
├── main.py               # Menú interactivo CLI
├── validators.py         # Módulo de validación y seguridad
├── data_manager.py      # Gestión de datos y persistencia (PostgreSQL + JSON)
├── predictor.py          # Motor de predicción
├── config.json          # Configuración externalizada
├── init.sql             # Script SQL para PostgreSQL
├── requirements.txt     # Dependencias Python
├── Dockerfile           # Imagen Docker
├── docker-compose.yml   # Orquestación de servicios
├── data/                # Directorio de datos JSON
├── logs/                # Directorio de logs
└── README.md           # Este archivo
```

## 🚀 Instalación

### Opción 1: Local (Python)

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Ejecutar modo interactivo
python main.py

# 3. O iniciar API
python api.py
```

### Opción 2: Docker (Recomendado)

```bash
# Iniciar todos los servicios (PostgreSQL + API + n8n)
docker-compose up -d

# Ver logs
docker-compose logs -f

# Detener servicios
docker-compose down
```

## 🗄️ Base de Datos PostgreSQL

El sistema incluye **datos históricos desde el 01/01/2025** con más de **400+ registros**.

### Juegos disponibles (27 en total):

**Juegos de 3 dígitos:**
- Triple Táchira, Táchira, Molitón, Triple A, Triple B
- Triple + Signo, El Arrimao, El Pegadito, Triple Facil
- Táchira Zodiacal, Triple Popular, Terminal, Cachito
- Triple, Triple A+B, Ñapa Gana, Triple Gana

**Juegos de 4 dígitos:**
- Super Gana, Super Gana Signo

## 📡 API REST (para n8n)

### Endpoints:

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/` | Información de la API |
| GET | `/api/health` | Verificar estado |
| GET | `/api/juegos` | Listar juegos disponibles |
| GET | `/api/stats` | Obtener estadísticas |
| POST | `/api/predict` | Realizar predicción |
| GET | `/api/data` | Obtener datos |
| POST | `/api/data` | Agregar nuevos registros |
| POST | `/api/backup` | Crear respaldo |

### Ejemplo de uso con n8n:

```json
// POST /api/predict
{
    "juego": "Triple Táchira",
    "fecha": "2026-03-22",
    "top_n": 5
}
```

**Respuesta:**
```json
{
    "success": true,
    "data": {
        "juego": "Triple Táchira",
        "prediccion": {
            "numero_principal": "123",
            "probabilidad": 35.5,
            "variaciones": [
                {"numero": "123", "probabilidad": 35.5},
                {"numero": "145", "probabilidad": 28.0}
            ]
        }
    }
}
```

## 🎮 Modo Interactivo (CLI)

```bash
python main.py
```

Menú disponible:
1. Realizar predicción (27 juegos)
2. Ver estadísticas
3. Comparar juegos
4. Agregar registro
5. Ver datos
6. Crear backup
7. Configuración

## 🔐 Características de Seguridad

- ✅ Validación de entradas (fechas, números, juegos)
- ✅ Sanitización contra XSS/SQL Injection
- ✅ Rate limiting (30 solicitudes/minuto)
- ✅ Soporte PostgreSQL con conexión segura
- ✅ Validación de rangos de fechas

## 🐳 Docker Compose

Servicios incluidos:
- **PostgreSQL 15** - Base de datos
- **API Flask** - Servidor REST
- **n8n** - Automatización (opcional)

### Puertos:
- API: `5000`
- PostgreSQL: `5432`
- n8n: `5678`

## 📊 Configuración

Editar `config.json` para ajustar:
- Conexión PostgreSQL
- Puerto de la API
- Rate limiting
- Juegos soportados

---

**Versión:** 2.1.0  
**Desarrollado por:** Grok & Sachano  
**Compatible con:** n8n, Python 3.8+, Docker, PostgreSQL
