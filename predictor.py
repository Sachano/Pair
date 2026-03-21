"""
Módulo de predicción de números de lotería.
Contiene la lógica principal de análisis y predicción.
"""

import random
import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import pandas as pd
from data_manager import DataManager


class LotteryPredictor:
    """Predictor de números de lotería basado en análisis estadístico."""
    
    def __init__(self, data_manager: DataManager):
        """
        Inicializa el predictor.
        
        Args:
            data_manager: Instancia de DataManager con los datos
        """
        self.data_manager = data_manager
        self.config = data_manager.config
        self.data = data_manager.load_data()
        self.df = pd.DataFrame(self.data)
    
    def _get_numero_length(self, juego: str) -> int:
        """Determina la longitud del número según la configuración."""
        # Buscar en juegos de 4 dígitos primero
        cuatro = self.config.get("juegos", {}).get("cuatro_digitos", [])
        for c in cuatro:
            if c.lower() in juego.lower() or juego.lower() in c.lower():
                return 4
        
        # Por defecto 3, a menos que se especifique otra cosa en config futura
        return 3
    
    def _format_numero(self, numero: str, juego: str) -> str:
        """Formatea un número según el tipo de juego."""
        length = self._get_numero_length(juego)
        return str(numero).zfill(length)
    
    def predecir(self, juego: str, fecha: str, hora: Optional[str] = None, top_n: int = 5) -> Dict:
        """
        Realiza una predicción para un juego, fecha y hora específicos.
        """
        # Recargar datos para asegurar que tenemos lo último
        self.data = self.data_manager.load_data()
        self.df = pd.DataFrame(self.data)
        
        if self.df.empty:
             return {"success": False, "error": "No hay datos disponibles en el sistema"}

        # Filtrar datos del juego (búsqueda flexible)
        filtro = self.df[self.df["juego"].str.contains(juego.split()[0], case=False, na=False)]
        
        if filtro.empty:
            return {
                "success": False,
                "error": f"No hay datos históricos suficientes para: {juego}",
                "juego": juego,
                "fecha": fecha
            }
        
        # Filtro opcional por hora
        if hora:
            filtro_hora = filtro[filtro["hora"].str.contains(hora, case=False, na=False)] if "hora" in filtro.columns else pd.DataFrame()
            if not filtro_hora.empty:
                filtro = filtro_hora

        total_disponible = len(filtro)
        numero_length = self._get_numero_length(juego)
        
        # Asegurar que los números tengan la longitud correcta para el análisis
        numeros = filtro["numero"].astype(str).str.zfill(numero_length)
        
        # 1. Análisis de Calientes (Más frecuentes)
        calientes = numeros.value_counts().head(5).index.tolist()
        
        # 2. Análisis de Fríos (Menos frecuentes)
        frios = numeros.value_counts().tail(5).index.tolist()

        # 3. Análisis por Posición
        posiciones = {}
        # Solo analizar hasta la longitud definida para este juego
        for i in range(min(numero_length, 4)): 
            try:
                pos_data = numeros.str[i].value_counts(normalize=True) * 100
                posiciones[f"pos_{i+1}"] = pos_data.to_dict()
            except:
                continue
        
        numero_predicho = ""
        prob_posiciones = []
        for i in range(numero_length):
            pos_dict = posiciones.get(f"pos_{i+1}", {})
            if pos_dict:
                digito_mas_frecuente = max(pos_dict, key=pos_dict.get)
                numero_predicho += str(digito_mas_frecuente)
                prob_posiciones.append(pos_dict[digito_mas_frecuente])
            else:
                # Si no hay datos para esa posición, usar un dígito aleatorio
                # NOTA: Esto es un fallback cuando hay datos insuficientes para el análisis
                # En producción, se debería requerir un mínimo de datos históricos
                numero_predicho += str(random.randint(0, 9))
                prob_posiciones.append(10.0)
        
        prob_promedio = sum(prob_posiciones) / len(prob_posiciones) if prob_posiciones else 0
        
        # 4. Generar Aproximados
        aproximados = self._generar_aproximados(numero_predicho, numero_length)
        
        # 5. Generar Variaciones
        variaciones = self._generar_variaciones(
            numero_predicho, top_n, prob_promedio, numero_length
        )
        
        # Día de la semana
        try:
            fecha_dt = datetime.strptime(fecha, "%Y-%m-%d")
            dia_semana_nombres = {
                "Monday": "Lunes", "Tuesday": "Martes", "Wednesday": "Miércoles",
                "Thursday": "Jueves", "Friday": "Viernes", "Saturday": "Sábado", "Sunday": "Domingo"
            }
            dia_semana = dia_semana_nombres.get(fecha_dt.strftime("%A"), fecha_dt.strftime("%A"))
        except:
            dia_semana = "Desconocido"
        
        return {
            "success": True,
            "juego": juego,
            "fecha": fecha,
            "hora": hora or "Cualquier hora",
            "dia_semana": dia_semana,
            "prediccion": {
                "numero_principal": numero_predicho,
                "probabilidad": round(prob_promedio, 2),
                "aproximados": aproximados,
                "datos_utilizados": total_disponible,
                "variaciones": variaciones,
                "calientes": calientes,
                "frios": frios
            },
            "recomendaciones": self._generar_recomendaciones(
                numero_predicho, variaciones, prob_promedio
            )
        }

    def _generar_aproximados(self, numero: str, length: int) -> List[str]:
        try:
            num_int = int(numero)
            max_val = 10**length
            aprox = [
                str((num_int + 1) % max_val).zfill(length),
                str((num_int - 1) % max_val).zfill(length)
            ]
            return list(set(aprox))
        except:
            return []

    def _generar_variaciones(self, numero_base: str, top_n: int, probabilidad: float, length: int) -> List[Dict]:
        variaciones = []
        try:
            num_int_base = int(numero_base)
            numeros_generados = {numero_base}
            rango = max(10, int(100 / (probabilidad + 1)))
            max_val = 10**length
            
            limit = 100
            while len(variaciones) < top_n and limit > 0:
                limit -= 1
                desplazamiento = random.randint(-rango, rango)
                if desplazamiento == 0: continue
                
                num_var = (num_int_base + desplazamiento) % max_val
                numero_str = str(num_var).zfill(length)
                
                if numero_str not in numeros_generados:
                    numeros_generados.add(numero_str)
                    distancia = abs(desplazamiento)
                    prob_est = max(1, probabilidad - (distancia * 0.1))
                    
                    variaciones.append({
                        "numero": numero_str,
                        "probabilidad": round(prob_est, 1),
                        "tipo": "Vecino" if distancia < 5 else "Estadístico"
                    })
        except:
            pass
        return variaciones

    def _generar_recomendaciones(self, numero: str, variaciones: List[Dict], prob: float) -> List[str]:
        recs = []
        if prob > 35:
            recs.append(f"🎯 Fuerte tendencia detectada para el número {numero}")
        else:
            recs.append(f"⚠️ Distribución dispersa. Se recomienda jugar el pool de variaciones")
        
        pool = [v["numero"] for v in variaciones[:3]]
        recs.append(f"💰 Sugerencia de inversión: {numero} y {', '.join(pool)}")
        return recs

    def obtener_estadisticas_juego(self, juego: str) -> Dict:
        if self.df.empty: return {"error": "Sin datos"}
        filtro = self.df[self.df["juego"].str.contains(juego.split()[0], case=False, na=False)]
        if filtro.empty: return {"error": "Sin datos para este juego"}
        
        return {
            "total": len(filtro),
            "top_numeros": filtro["numero"].value_counts().head(5).to_dict(),
            "ultima_fecha": filtro["fecha"].max(),
            "horas_frecuentes": filtro["hora"].value_counts().head(3).to_dict() if "hora" in filtro.columns else {}
        }


def formatear_predicción(prediccion: Dict) -> str:
    if not prediccion.get("success", False):
        return f"❌ Error: {prediccion.get('error')}"
    
    p = prediccion["prediccion"]
    lineas = [
        "\n" + "═" * 50,
        f"  🎰 **RESULTADOS DE PREDICCIÓN: {prediccion['juego'].upper()}** 🎰",
        "═" * 50,
        f"  📅 **Día:** {prediccion['dia_semana']} | {prediccion['fecha']}",
        f"  ⏰ **Hora sugerida:** {prediccion['hora']}",
        "─" * 50,
        f"  🔥 **NÚMERO PRINCIPAL:**  👉 【 {p['numero_principal']} 】 👈",
        f"  📊 **Probabilidad:**       {p['probabilidad']}%",
        "─" * 50,
        f"  ✨ **Números Aproximados:** {', '.join(p['aproximados'])}",
        f"  ⚡ **Calientes:**           {', '.join(p['calientes'][:3])}",
        f"  ❄️ **Fríos:**               {', '.join(p['frios'][:3])}",
        "─" * 50,
        "  🚀 **Pool de variaciones recomendadas:**",
    ]
    
    for v in p["variaciones"][:4]:
        lineas.append(f"    • {v['numero']} ({v['probabilidad']}%) - {v['tipo']}")
    
    lineas.append("─" * 50)
    lineas.append("  💡 **RECOMENDACIONES:**")
    for r in prediccion["recomendaciones"]:
        lineas.append(f"    {r}")
    lineas.append("═" * 50 + "\n")
    
    return "\n".join(lineas)
