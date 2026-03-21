"""
SISTEMA DE PREDICCIÓN DE LOTERÍA v2.1
Interfaz de línea de comandos para el motor de predicciones.
"""

import sys
import os
import io
from datetime import datetime

# Forzar salida en UTF-8 para evitar errores en Windows
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from data_manager import DataManager
from predictor import LotteryPredictor, formatear_predicción
from validators import InputValidator

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def mostrar_banner():
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║    🎰 SISTEMA DE PREDICCIÓN LOTERÍA TÁCHIRA v2.1 🎰        ║
║                                                              ║
║    Base de Datos: PostgreSQL + JSON                          ║
║    Modo: 1 - 4 Cifras Soportado                              ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """)

def mostrar_menu():
    print("\n" + "="*60)
    print("📋 MENÚ PRINCIPAL")
    print("="*60)
    print("1. 🎯 Realizar prediccion (1-4 cifras)")
    print("2. 📊 Ver estadísticas de un juego")
    print("3. 📈 Comparar todos los juegos")
    print("4. ➕ Agregar nuevo registro")
    print("5. 📁 Ver datos disponibles")
    print("6. 💾 Respaldar datos (JSON)")
    print("0. 🚪 Salir")
    print("-" * 60)
    return input("👉 Selecciona una opción: ")

def menu_prediccion(predictor, data_manager):
    clear_screen()
    print("-" * 40)
    print("🎯 MODO PREDICCIÓN")
    print("-" * 40)
    
    juegos = data_manager.get_juegos_disponibles()
    if not juegos:
        print("❌ No hay juegos configurados en el sistema.")
        input("\nPresiona Enter para volver...")
        return

    print("\n📌 Juegos disponibles:")
    for i, juego in enumerate(juegos, 1):
        print(f"   {i:2d}. {juego}")
    
    try:
        opcion = int(input(f"\nSelecciona juego (1-{len(juegos)}): "))
        if 1 <= opcion <= len(juegos):
            juego_sel = juegos[opcion-1]
            fecha = input("Fecha (YYYY-MM-DD) o Enter para HOY: ").strip()
            if not fecha:
                fecha = datetime.now().strftime("%Y-%m-%d")
                print(f"   → Usando fecha de hoy: {fecha}")
            
            hora = input("Hora específica (ej. 10:00 AM) o Enter para todas: ").strip()
            
            print("\n🔄 Generando predicción...")
            res = predictor.predecir(juego_sel, fecha, hora if hora else None)
            print(formatear_predicción(res))
        else:
            print("❌ Opción inválida")
    except ValueError:
        print("❌ Debe ingresar un número")
    
    input("\n⏎ Presiona Enter para continuar...")

def main():
    # Inicializar componentes
    data_manager = DataManager()
    
    print("🔄 Cargando datos...")
    data_manager.load_data()
    
    predictor = LotteryPredictor(data_manager)
    
    while True:
        clear_screen()
        mostrar_banner()
        opcion = mostrar_menu()
        
        if opcion == "1":
            menu_prediccion(predictor, data_manager)
        elif opcion == "2":
            # Implementar similar a predicción para elegir juego
            juegos = data_manager.get_juegos_disponibles()
            if not juegos:
                print("❌ No hay juegos configurados.")
            else:
                print("\n📌 Elige el juego:")
                for i, j in enumerate(juegos, 1): print(f" {i}. {j}")
                try:
                    sel = int(input("Seleccion: "))
                    if 1 <= sel <= len(juegos):
                        stats = predictor.obtener_estadisticas_juego(juegos[sel-1])
                        print(f"\n📊 Estadísticas para {juegos[sel-1]}:")
                        for k, v in stats.items(): print(f"  {k}: {v}")
                    else:
                        print("❌ Selección fuera de rango")
                except ValueError:
                    print("❌ Debe ingresar un número válido")
                except IndexError:
                    print("❌ Índice de juego inválido")
                except Exception as e:
                    print(f"❌ Error: {e}")
            input("\nEnter para continuar...")
        elif opcion == "0":
            print("\n👋 ¡Hasta luego!")
            break
        else:
            print("\n⚠️ Opción no implementada aún en este menú.")
            input("\nEnter para continuar...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Programa finalizado por el usuario.")
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
