# 🎰 Sistema de Predicción Lotería Táchira v2.1

> ⚠️ **AVISO IMPORTANTE - PROTOTIPO BETA**
> 
> Este proyecto es un **prototipo en versión muy beta**. 
> 
> - **NO es exacto** - Las predicciones NO garantizan ningún resultado
> - **Se aproxima bastante** - Utiliza análisis estadístico histórico para sugerir números basándose en patrones
> - **Uso educativo** - Este sistema debe usarse solo con fines educativos y de entretenimiento
> - **Sin garantías** - Los creadores no asumen responsabilidad por cualquier uso indebido o pérdidas financieras

---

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
| GET | `/juegos` | Listar juegos disponibles |
| GET | `/stats/<juego>` | Obtener estadísticas de un juego |
| POST | `/predict` | Realizar predicción |
| POST | `/predict/enhanced` | Predicción mejorada con más detalles |
| GET | `/data` | Obtener todos los datos |
| POST | `/data` | Agregar nuevos registros |

### Ejemplo de uso con n8n:

```json
// POST /predict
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
    "juego": "Triple Táchira",
    "fecha": "2026-03-22",
    "dia_semana": "Domingo",
    "datos_dias": 15,
    "prediccion": {
        "numero_principal": "123",
        "probabilidad": 35.5,
        "datos_utilizados": 45,
        "calientes": [...],
        "frios": [...],
        "proximos": [...],
        "variaciones": [...]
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
- n8n: `5678` (usuario: admin, contraseña: admin123)

## 📊 Configuración

Editar `config.json` para ajustar:
- Conexión PostgreSQL
- Puerto de la API
- Rate limiting
- Juegos soportados

---

## ⚠️ DISCLAIMER

Este software es un **prototipo experimental**. Las predicciones se basan únicamente en análisis estadístico de datos históricos y **NO garantizan ningún resultado**.

El uso de este sistema para apuestas o juegos de azar es responsabilidad exclusiva del usuario. Los creadores no se hacen responsables de pérdidas económicas o cualquier otro daño derivado del uso de este software.

**Este proyecto es solo para fines educativos y de entretenimiento.**

---

**Versión:** 2.1.0 (Beta)  
**Desarrollado por:** Grok & Sachano  
**Compatible con:** n8n, Python 3.8+, Docker, PostgreSQL
