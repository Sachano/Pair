"""
Módulo de validación y seguridad para el sistema de predicción de lotería.
Proporciona funciones de sanitización, validación y seguridad.
"""

import re
import html
from datetime import datetime
from typing import Optional, Tuple, List
from dataclasses import dataclass


@dataclass
class ValidationResult:
    """Resultado de una validación."""
    is_valid: bool
    error_message: Optional[str] = None
    sanitized_value: Optional[str] = None


class InputValidator:
    """Clase para validar y sanitizar entradas de usuario."""
    
    # Juegos válidos permitidos
    VALID_JUEGOS = [
        "Triple Táchira",
        "Táchira",
        "Super Gana",
        "Molitón",
        "Moliton",
        "Triple A",
        "Triple B",
        "Triple + Signo",
        "Triple Signo",
        "El Arrimao",
        "Arrimao",
        "El Pegadito",
        "Pegadito",
        "Triple Facil",
        "Triple Fácil",
        "Táchira Zodiacal",
        "Zodiacal",
        "Triple Popular",
        "Popular",
        "Terminal",
        "Cachito",
        "Triple",
        "Triple A+B",
        "Ñapa Gana",
        "Ñapa",
        "Triple Gana",
        "Super Gana Signo",
        "Triple Gana Signo"
    ]
    
    # Patrones regex para validación
    DATE_PATTERN = re.compile(r'^\d{4}-\d{2}-\d{2}$')
    NUMBER_PATTERN = re.compile(r'^\d{3,5}$')
    SIGNO_PATTERN = re.compile(r'^[A-Z]{3}$')
    
    # Caracteres peligrosos a filtrar
    DANGEROUS_CHARS = ['<', '>', '"', "'", '&', ';', '|', '`', '$', '(', ')']
    
    @classmethod
    def sanitize_string(cls, value: str, max_length: int = 100) -> str:
        """
        Sanitiza una cadena de texto eliminando caracteres peligrosos.
        
        Args:
            value: Cadena a sanitizar
            max_length: Longitud máxima permitida
            
        Returns:
            Cadena sanitizada
        """
        if not isinstance(value, str):
            value = str(value)
        
        # Eliminar espacios en blanco excesivos
        value = ' '.join(value.split())
        
        # Truncar a la longitud máxima
        if len(value) > max_length:
            value = value[:max_length]
        
        # Escapar HTML
        value = html.escape(value)
        
        # Eliminar caracteres peligrosos
        for char in cls.DANGEROUS_CHARS:
            value = value.replace(char, '')
        
        return value.strip()
    
    @classmethod
    def validate_date(cls, date_str: str) -> ValidationResult:
        """
        Valida que una fecha tenga el formato correcto YYYY-MM-DD.
        
        Args:
            date_str: Cadena de fecha a validar
            
        Returns:
            ValidationResult con el resultado de la validación
        """
        if not date_str:
            return ValidationResult(False, "La fecha no puede estar vacía")
        
        # Sanitizar primero
        date_str = cls.sanitize_string(date_str, 10)
        
        # Verificar formato
        if not cls.DATE_PATTERN.match(date_str):
            return ValidationResult(False, "Formato de fecha inválido. Use YYYY-MM-DD")
        
        # Verificar que sea una fecha válida
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            return ValidationResult(False, "Fecha inválida")
        
        # Verificar que no sea una fecha futura lejana (más de 1 año)
        fecha = datetime.strptime(date_str, "%Y-%m-%d")
        ahora = datetime.now()
        diferencia = (fecha - ahora).days
        
        if diferencia > 365:
            return ValidationResult(False, "La fecha no puede ser mayor a 1 año en el futuro")
        
        return ValidationResult(True, sanitized_value=date_str)
    
    @classmethod
    def validate_juego(cls, juego: str) -> ValidationResult:
        """
        Valida que el nombre del juego sea válido.
        
        Args:
            juego: Nombre del juego a validar
            
        Returns:
            ValidationResult con el resultado de la validación
        """
        if not juego:
            return ValidationResult(False, "El juego no puede estar vacío")
        
        # Sanitizar
        juego = cls.sanitize_string(juego, 50)
        
        # Verificar que el juego sea válido (contiene parte del nombre)
        juego_lower = juego.lower()
        for valid_juego in cls.VALID_JUEGOS:
            if valid_juego.lower() in juego_lower or juego_lower in valid_juego.lower():
                return ValidationResult(True, sanitized_value=valid_juego)
        
        return ValidationResult(
            False, 
            f"Juego inválido. Juegos permitidos: {', '.join(cls.VALID_JUEGOS)}"
        )
    
    @classmethod
    def validate_numero(cls, numero: str) -> ValidationResult:
        """
        Valida que un número de lotería sea válido.
        
        Args:
            numero: Número a validar
            
        Returns:
            ValidationResult con el resultado de la validación
        """
        if not numero:
            return ValidationResult(False, "El número no puede estar vacío")
        
        # Sanitizar
        numero = cls.sanitize_string(numero, 5)
        
        # Solo dígitos
        if not numero.isdigit():
            return ValidationResult(False, "El número debe contener solo dígitos")
        
        # Longitud válida (1-4 dígitos para todos los juegos)
        if len(numero) < 1 or len(numero) > 4:
            return ValidationResult(False, "El número debe tener entre 1 y 4 dígitos")
        
        return ValidationResult(True, sanitized_value=numero)
    
    @classmethod
    def validate_signo(cls, signo: Optional[str]) -> ValidationResult:
        """
        Valida que un signo zodiacal sea válido.
        
        Args:
            signo: Signo a validar
            
        Returns:
            ValidationResult con el resultado de la validación
        """
        if not signo:
            return ValidationResult(True, sanitized_value=None)
        
        # Sanitizar
        signo = cls.sanitize_string(signo.upper(), 3)
        
        if not cls.SIGNO_PATTERN.match(signo):
            return ValidationResult(False, "Signo inválido (3 letras mayúsculas)")
        
        # Lista de signos válidos
        SIGNOS_VALIDOS = [
            'ARI', 'TAU', 'GEM', 'CAN', 'LEO', 'VIR',
            'LIB', 'ESC', 'SAG', 'CAP', 'ACU', 'PIC'
        ]
        
        if signo not in SIGNOS_VALIDOS:
            return ValidationResult(
                False, 
                f"Signo inválido. Use: {', '.join(SIGNOS_VALIDOS)}"
            )
        
        return ValidationResult(True, sanitized_value=signo)
    
    @classmethod
    def validate_fecha_range(cls, fecha_inicio: str, fecha_fin: str) -> ValidationResult:
        """
        Valida un rango de fechas.
        
        Args:
            fecha_inicio: Fecha de inicio
            fecha_fin: Fecha de fin
            
        Returns:
            ValidationResult con el resultado de la validación
        """
        # Validar cada fecha
        result_inicio = cls.validate_date(fecha_inicio)
        if not result_inicio.is_valid:
            return result_inicio
        
        result_fin = cls.validate_date(fecha_fin)
        if not result_fin.is_valid:
            return result_fin
        
        # Verificar orden
        inicio = datetime.strptime(fecha_inicio, "%Y-%m-%d")
        fin = datetime.strptime(fecha_fin, "%Y-%m-%d")
        
        if inicio > fin:
            return ValidationResult(False, "La fecha de inicio debe ser anterior a la fecha fin")
        
        # Verificar rango máximo (1 año)
        diferencia = (fin - inicio).days
        if diferencia > 365:
            return ValidationResult(False, "El rango de fechas no puede exceder 1 año")
        
        return ValidationResult(True)


class SecurityManager:
    """Gestor de seguridad de la aplicación."""
    
    @staticmethod
    def check_sql_injection(value: str) -> bool:
        """Detecta posibles intentos de SQL injection."""
        sql_keywords = [
            'SELECT', 'INSERT', 'UPDATE', 'DELETE', 'DROP', 
            'CREATE', 'ALTER', 'EXEC', 'UNION', '--', ';'
        ]
        value_upper = value.upper()
        return any(keyword in value_upper for keyword in sql_keywords)
    
    @staticmethod
    def check_xss(value: str) -> bool:
        """Detecta posibles intentos de XSS."""
        xss_patterns = [
            '<script', 'javascript:', 'onerror=', 'onload=',
            '<iframe', 'eval(', 'document.cookie'
        ]
        value_lower = value.lower()
        return any(pattern in value_lower for pattern in xss_patterns)
    
    @staticmethod
    def validate_api_request(data: dict, required_fields: List[str]) -> Tuple[bool, str]:
        """
        Valida una solicitud API.
        
        Args:
            data: Datos de la solicitud
            required_fields: Campos requeridos
            
        Returns:
            Tupla (es_válida, mensaje_error)
        """
        if not data:
            return False, "No se recibieron datos"
        
        # Verificar campos requeridos
        for field in required_fields:
            if field not in data or not data[field]:
                return False, f"Campo requerido faltante: {field}"
        
        # Verificar contenido sospechoso
        for key, value in data.items():
            if isinstance(value, str):
                if SecurityManager.check_sql_injection(value):
                    return False, f"Contenido sospechoso detectado en {key}"
                if SecurityManager.check_xss(value):
                    return False, f"Posible ataque XSS detectado en {key}"
        
        return True, ""
