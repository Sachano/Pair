"""
Módulo de manejo de datos y persistencia.
Gestiona la carga, guardado y respaldo de datos de lotería.
Soporta PostgreSQL y JSON local.
"""

import json
import os
import shutil
from datetime import datetime, date
from typing import List, Dict, Optional
from pathlib import Path
import pandas as pd


class DatabaseManager:
    """Gestor de base de datos PostgreSQL."""
    
    def __init__(self, connection_string: str = None):
        """
        Inicializa el gestor de base de datos.
        """
        self.connection_string = connection_string
        self.connection = None
        self._connected = False
    
    def connect(self) -> bool:
        """Establece conexión a PostgreSQL."""
        if not self.connection_string:
            return False
        
        try:
            import psycopg2
            from psycopg2.extras import RealDictCursor
            self.connection = psycopg2.connect(self.connection_string, cursor_factory=RealDictCursor)
            self._connected = True
            return True
        except ImportError:
            print("⚠️ psycopg2 no está instalado")
            return False
        except Exception as e:
            print(f"⚠️ Error conectando a PostgreSQL: {e}")
            return False
    
    def disconnect(self):
        """Cierra la conexión."""
        if self.connection:
            self.connection.close()
            self._connected = False
    
    def is_connected(self) -> bool:
        """Verifica si hay conexión activa."""
        return self._connected and self.connection
    
    def get_resultados(self, juego: str = None, limit: int = 1000) -> List[Dict]:
        """Obtiene resultados con filtros opcionales."""
        if not self.is_connected():
            return []
        
        try:
            with self.connection.cursor() as cursor:
                query = """
                    SELECT r.fecha, r.hora, j.nombre as juego, r.numero, r.signo
                    FROM resultados r
                    JOIN juegos j ON r.juego_id = j.id
                    WHERE 1=1
                """
                params = []
                if juego:
                    query += " AND j.nombre ILIKE %s"
                    params.append(f"%{juego}%")
                
                query += " ORDER BY r.fecha DESC, r.hora DESC LIMIT %s"
                params.append(limit)
                
                cursor.execute(query, tuple(params))
                # Los resultados ya son dicts gracias a RealDictCursor
                results = cursor.fetchall()
                # Convertir objetos datetime/time a strings para JSON
                for r in results:
                    if isinstance(r['fecha'], (datetime, datetime.date)):
                        r['fecha'] = r['fecha'].strftime('%Y-%m-%d')
                    if r.get('hora'):
                        r['hora'] = str(r['hora'])
                return results
        except Exception as e:
            print(f"⚠️ Error en consulta: {e}")
            return []

    def add_resultado(self, fecha: str, juego: str, numero: str, hora: Optional[str] = None, signo: Optional[str] = None) -> bool:
        """Agrega un nuevo resultado."""
        if not self.is_connected():
            return False
        
        try:
            with self.connection.cursor() as cursor:
                # Primero obtener el juego_id
                cursor.execute("SELECT id FROM juegos WHERE nombre = %s", (juego,))
                result = cursor.fetchone()
                if not result:
                    # Intentar insertar el juego si no existe? Mejor no, debe estar en init.sql
                    print(f"⚠️ Juego no encontrado en DB: {juego}")
                    return False
                
                juego_id = result['id']
                
                # Insertar resultado
                query = """
                    INSERT INTO resultados (juego_id, numero, fecha, signo, hora)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT DO NOTHING
                """
                cursor.execute(query, (juego_id, numero, fecha, signo, hora))
                self.connection.commit()
                return True
        except Exception as e:
            print(f"⚠️ Error agregando resultado: {e}")
            return False


class DataManager:
    """Gestor de datos con soporte PostgreSQL y JSON."""
    
    def __init__(self, config_file: str = "config.json"):
        """Inicializa el gestor de datos usando la configuración."""
        self.config = self._load_config(config_file)
        self.storage_file = self.config.get("data", {}).get("storage_file", "data/lottery_data.json")
        self.use_postgres = self.config.get("database", {}).get("use_postgres", False)
        self.conn_string = self.config.get("database", {}).get("connection_string")
        
        # Sobrescribir con variables de entorno si existen (Docker)
        env_use_postgres = os.getenv("USE_POSTGRES")
        if env_use_postgres:
            self.use_postgres = env_use_postgres.lower() == "true"
        
        env_conn = os.getenv("POSTGRES_CONNECTION")
        if env_conn:
            self.conn_string = env_conn

        self.db = DatabaseManager(self.conn_string) if self.use_postgres else None
        if self.db:
            self.db.connect()
            
        self.data: List[Dict] = []
        self._ensure_storage_dir()

    def _load_config(self, path: str) -> Dict:
        try:
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except:
            pass
        return {}

    def _ensure_storage_dir(self):
        directory = os.path.dirname(self.storage_file)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)

    def load_data(self) -> List[Dict]:
        """Carga datos desde DB o JSON."""
        if self.db and self.db.is_connected():
            try:
                self.data = self.db.get_resultados()
                if self.data:
                    # Guardar en JSON como caché/backup
                    self.save_data()
                    return self.data
            except Exception as e:
                print(f"⚠️ Error cargando de DB, usando JSON: {e}")

        # Fallback a JSON
        try:
            if os.path.exists(self.storage_file):
                with open(self.storage_file, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
                    return self.data
        except:
            pass
        
        return []

    def save_data(self) -> bool:
        """Guarda datos en JSON local."""
        try:
            self._ensure_storage_dir()
            with open(self.storage_file, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"❌ Error al guardar datos: {e}")
            return False

    def add_record(self, fecha: str, juego: str, numero: str, hora: Optional[str] = None, signo: Optional[str] = None) -> bool:
        """Agrega un registro a DB y/o JSON."""
        success = False
        if self.db and self.db.is_connected():
            success = self.db.add_resultado(fecha, juego, numero, hora, signo)
        
        # También guardar en memoria y JSON
        # Evitar duplicados en memoria
        is_duplicate = any(r['fecha'] == fecha and r['juego'] == juego and r['numero'] == numero and r.get('hora') == hora for r in self.data)
        
        if not is_duplicate:
            self.data.append({
                "fecha": fecha,
                "hora": hora,
                "juego": juego,
                "numero": numero,
                "signo": signo
            })
            self.save_data()
            success = True
            
        return success

    def get_juegos_disponibles(self) -> List[str]:
        # Usar los de config si están disponibles, si no, del histórico
        tres = self.config.get("juegos", {}).get("tres_digitos", [])
        cuatro = self.config.get("juegos", {}).get("cuatro_digitos", [])
        if tres or cuatro:
            return list(set(tres + cuatro))
        
        return list(set(r['juego'] for r in self.data)) if self.data else []
