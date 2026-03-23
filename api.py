from flask import Flask, request, jsonify
from flask_cors import CORS
from data_manager import DataManager
from predictor import LotteryPredictor
from validators import InputValidator
import os

app = Flask(__name__)
CORS(app)

# Inicializar componentes
data_manager = DataManager()
predictor = LotteryPredictor(data_manager)

@app.route("/", methods=["GET"])
def read_root():
    return jsonify({
        "status": "online", 
        "message": "Lottery Predictor API v2.1 (Flask) is running",
        "database": "postgresql" if data_manager.use_postgres else "json"
    })

@app.route("/juegos", methods=["GET"])
def get_juegos():
    return jsonify({"juegos": data_manager.get_juegos_disponibles()})

@app.route("/predict", methods=["POST"])
def predict():
    data = request.json
    if not data:
        return jsonify({"success": False, "error": "No data provided"}), 400
    
    juego = data.get("juego")
    fecha = data.get("fecha")
    hora = data.get("hora")
    top_n = data.get("top_n", 4)  # Por defecto 4 ahora
    
    if not juego or not fecha:
        return jsonify({"success": False, "error": "Juego and Fecha are required"}), 400
    
    # Validate input using InputValidator
    juego_result = InputValidator.validate_juego(juego)
    if not juego_result.is_valid:
        return jsonify({"success": False, "error": juego_result.error_message}), 400
    
    fecha_result = InputValidator.validate_date(fecha)
    if not fecha_result.is_valid:
        return jsonify({"success": False, "error": fecha_result.error_message}), 400
    
    if hora:
        hora = InputValidator.sanitize_string(hora, 20)
    
    if top_n is not None:
        try:
            top_n = int(top_n)
            if top_n < 1 or top_n > 10:
                top_n = 4
        except (ValueError, TypeError):
            top_n = 4
        
    result = predictor.predecir(
        juego=juego_result.sanitized_value,
        fecha=fecha_result.sanitized_value,
        hora=hora,
        top_n=top_n
    )
    
    if not result["success"]:
        return jsonify(result), 404
        
    return jsonify(result)


@app.route("/predict/enhanced", methods=["POST"])
def predict_enhanced():
    """
    Endpoint mejorado que devuelve las 4 mejores opciones separadas por categorías.
    Cada número incluye información de los días y horas donde ha salido.
    """
    data = request.json
    if not data:
        return jsonify({"success": False, "error": "No data provided"}), 400
    
    juego = data.get("juego")
    fecha = data.get("fecha")
    hora = data.get("hora")
    
    if not juego or not fecha:
        return jsonify({"success": False, "error": "Juego and Fecha are required"}), 400
    
    # Validar juego
    juego_result = InputValidator.validate_juego(juego)
    if not juego_result.is_valid:
        return jsonify({"success": False, "error": juego_result.error_message}), 400
    
    # Validar fecha
    fecha_result = InputValidator.validate_date(fecha)
    if not fecha_result.is_valid:
        return jsonify({"success": False, "error": fecha_result.error_message}), 400
    
    if hora:
        hora = InputValidator.sanitize_string(hora, 20)
    
    # Usar siempre 4 para el endpoint mejorado
    result = predictor.predecir(
        juego=juego_result.sanitized_value,
        fecha=fecha_result.sanitized_value,
        hora=hora,
        top_n=4
    )
    
    if not result["success"]:
        return jsonify(result), 404
    
    # Verificar si hay suficientes datos (mínimo 5 días)
    dias_datos = result.get("datos_dias", 0)
    if dias_datos < 5:
        result["warning"] = f"Solo hay datos de {dias_datos} días. Se recomienda al menos 5 días para mejores predicciones."
    
    return jsonify(result)

@app.route("/stats/<juego>", methods=["GET"])
def get_stats(juego):
    stats = predictor.obtener_estadisticas_juego(juego)
    if "error" in stats:
        return jsonify(stats), 404
    return jsonify(stats)

@app.route("/data", methods=["POST"])
def add_data():
    record = request.json
    if not record:
        return jsonify({"status": "error", "message": "No data"}), 400
    
    # Validate all inputs using InputValidator
    juego_result = InputValidator.validate_juego(record.get("juego", ""))
    if not juego_result.is_valid:
        return jsonify({"status": "error", "message": f"Juego inválido: {juego_result.error_message}"}), 400
    
    fecha_result = InputValidator.validate_date(record.get("fecha", ""))
    if not fecha_result.is_valid:
        return jsonify({"status": "error", "message": f"Fecha inválida: {fecha_result.error_message}"}), 400
    
    numero_result = InputValidator.validate_numero(record.get("numero", ""))
    if not numero_result.is_valid:
        return jsonify({"status": "error", "message": f"Número inválido: {numero_result.error_message}"}), 400
    
    hora = record.get("hora")
    if hora:
        hora = InputValidator.sanitize_string(hora, 20)
    
    signo_result = InputValidator.validate_signo(record.get("signo"))
    if not signo_result.is_valid:
        return jsonify({"status": "error", "message": f"Signo inválido: {signo_result.error_message}"}), 400
    
    try:
        success = data_manager.add_record(
            fecha=fecha_result.sanitized_value,
            juego=juego_result.sanitized_value,
            numero=numero_result.sanitized_value,
            hora=hora,
            signo=signo_result.sanitized_value
        )
        
        if not success:
            return jsonify({"status": "ignored", "message": "Duplicate or invalid record"}), 200
            
        return jsonify({"status": "success", "message": "Record added"})
    except Exception as e:
        return jsonify({"status": "error", "message": f"Error al guardar datos: {str(e)}"}), 500

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
