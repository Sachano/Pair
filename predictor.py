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
    
    def predecir(self, juego: str, fecha: str, hora: Optional[str] = None, top_n: int = 4) -> Dict:
        """
        Realiza una predicción para un juego, fecha y hora específicos.
        Versión mejorada con 4 opciones separadas por categorías.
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
        
        # Convertir fecha a datetime para análisis
        filtro = filtro.copy()
        filtro['fecha_dt'] = pd.to_datetime(filtro['fecha'], errors='coerce')
        filtro['dia_semana'] = filtro['fecha_dt'].dt.day_name()
        
        # Calcular días únicos en los datos
        dias_unicos = filtro['fecha_dt'].dt.date.nunique()
        
        # Filtro opcional por hora
        if hora:
            filtro_hora = filtro[filtro["hora"].str.contains(hora, case=False, na=False)] if "hora" in filtro.columns else pd.DataFrame()
            if not filtro_hora.empty:
                filtro = filtro_hora

        total_disponible = len(filtro)
        numero_length = self._get_numero_length(juego)
        
        # Asegurar que los números tengan la longitud correcta para el análisis
        numeros = filtro["numero"].astype(str).str.zfill(numero_length)
        
        # 1. Análisis de Calientes (Más frecuentes) - TOP 4
        calientes_df = numeros.value_counts().head(4)
        calientes = []
        for num, count in calientes_df.items():
            # Obtener días y horas para este número
            dias_horas = self._obtener_dias_horas_numero(filtro, num, numero_length)
            calientes.append({
                "numero": num,
                "veces": int(count),
                "dias": dias_horas["dias"],
                "horas": dias_horas["horas"]
            })
        
        # 2. Análisis de Fríos (Menos frecuentes) - TOP 4
        frios_df = numeros.value_counts().tail(4)
        frios = []
        for num, count in frios_df.items():
            dias_horas = self._obtener_dias_horas_numero(filtro, num, numero_length)
            frios.append({
                "numero": num,
                "veces": int(count),
                "dias": dias_horas["dias"],
                "horas": dias_horas["horas"]
            })

        # 3. Análisis por Posición
        posiciones = {}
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
                numero_predicho += str(random.randint(0, 9))
                prob_posiciones.append(10.0)
        
        prob_promedio = sum(prob_posiciones) / len(prob_posiciones) if prob_posiciones else 0
        
        # 4. Generar Próximos (aproximados +1 y -1)
        proximos = self._generar_proximos_mejorados(numero_predicho, numero_length, filtro)
        
        # 5. Generar Variaciones - TOP 4
        variaciones = self._generar_variaciones(
            numero_predicho, 4, prob_promedio, numero_length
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
            "datos_dias": dias_unicos,
            "prediccion": {
                "numero_principal": numero_predicho,
                "probabilidad": round(prob_promedio, 2),
                "datos_utilizados": total_disponible,
                # Categorías separadas
                "calientes": calientes,
                "frios": frios,
                "proximos": proximos,
                "variaciones": variaciones
            },
            "recomendaciones": self._generar_recomendaciones(
                numero_predicho, variaciones, prob_promedio
            )
        }
    
    def _obtener_dias_horas_numero(self, df: pd.DataFrame, numero: str, length: int) -> Dict:
        """Obtiene los días y horas asociados a un número específico."""
        num_original = numero.lstrip('0') if numero.lstrip('0') else '0'
        filtro_num = df[df["numero"].astype(str).str.zfill(length) == numero]
        
        # Días de la semana
        dias_map = {
            "Monday": "Lunes", "Tuesday": "Martes", "Wednesday": "Miércoles",
            "Thursday": "Jueves", "Friday": "Viernes", "Saturday": "Sábado", "Sunday": "Domingo"
        }
        dias = filtro_num['dia_semana'].value_counts().to_dict()
        dias = {dias_map.get(d, d): int(c) for d, c in dias.items()}
        
        # Horas
        horas = filtro_num['hora'].value_counts().to_dict() if 'hora' in filtro_num.columns else {}
        horas = {str(h): int(c) for h, c in horas.items()}
        
        return {"dias": dias, "horas": horas}
    
    def _generar_proximos_mejorados(self, numero: str, length: int, df: pd.DataFrame) -> List[Dict]:
        """Genera números próximos con información de días y horas."""
        proximos = []
        try:
            num_int = int(numero)
            max_val = 10**length
            
            for offset in [-2, -1, 1, 2]:
                num_prox = (num_int + offset) % max_val
                num_str = str(num_prox).zfill(length)
                dias_horas = self._obtener_dias_horas_numero(df, num_str, length)
                proximos.append({
                    "numero": num_str,
                    "desplazamiento": offset,
                    "dias": dias_horas["dias"],
                    "horas": dias_horas["horas"]
                })
        except:
            pass
        return proximos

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
