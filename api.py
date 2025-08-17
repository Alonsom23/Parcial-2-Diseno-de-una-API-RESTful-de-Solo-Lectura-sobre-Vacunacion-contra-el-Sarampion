from flask import Flask, jsonify
from .data_manager import get_vaccination_data
import random

app = Flask(__name__)

# --- Datos Simulados para Provincias (ya que el Banco Mundial no ofrece datos provinciales) ---
# Esto es una simulación basada en el requerimiento del tar
PROVINCIAS_PANAMA = [
    "Bocas del Toro", "Coclé", "Colón", "Chiriquí", "Darién", "Herrera",
    "Los Santos", "Panamá", "Veraguas", "Emberá", "Guna Yala", "Ngäbe-Buglé"
]

def simulate_regional_data(year_data):
    """
    Simula datos de vacunación a nivel provincial basados en el dato nacional anual.
    Añade una pequeña variación aleatoria para simular heterogeneidad.
    """
    if not year_data:
        return []

    simulated_results = []
    national_value = year_data['valor_porcentaje']

    for provincia in PROVINCIAS_PANAMA:
        # Generar una variación aleatoria (ej. +/- 5% del valor nacional)
        deviation = random.uniform(-0.05, 0.05) * national_value
        simulated_value = max(0, min(100, national_value + deviation)) # Asegura que esté entre 0 y 100

        simulated_results.append({
            "provincia": provincia,
            "año": year_data['año'],
            "valor_porcentaje": round(simulated_value, 2),
            "indicador": year_data['indicador'],
            "pais": year_data['pais'],
            "nota": "Dato provincial simulado, no del Banco Mundial real."
        })
    return simulated_results

# --- Endpoints de la API ---

@app.route('/')
def welcome():
    return jsonify({
        "message": "Bienvenido a la API de Vacunación contra el Sarampión en Panamá.",
        "endpoints_disponibles": {
            "/vacunas": "Devuelve todos los registros históricos de vacunación.",
            "/vacunas/<año>": "Devuelve el registro de un año específico (ej. /vacunas/2001).",
            "/vacunas/provincia/<nombre>": "Devuelve datos simulados por provincia/región para un año específico."
        }
    })

@app.route('/vacunas', methods=['GET'])
def get_all_vaccination_records():
    """
    Endpoint: GET /vacunas
    Devuelve todos los registros históricos de vacunación.
    """
    data = get_vaccination_data()
    if data is None: # Error al cargar datos
        return jsonify({"error": "No se pudieron cargar los datos de vacunación. Inténtalo más tarde."}), 500
    if not data:
        return jsonify({"message": "No hay datos de vacunación disponibles."}), 200 # O 404 si es un recurso que debería existir

    return jsonify(data), 200

@app.route('/vacunas/<int:year>', methods=['GET'])
def get_vaccination_by_year(year):
    """
    Endpoint: GET /vacunas/<año>
    Devuelve el registro correspondiente al año especificado.
    """
    data = get_vaccination_data()
    if data is None:
        return jsonify({"error": "No se pudieron cargar los datos de vacunación. Inténtalo más tarde."}), 500

    record = next((item for item in data if item['año'] == year), None)

    if record:
        return jsonify(record), 200
    else:
        return jsonify({"message": f"No se encontró registro de vacunación para el año {year}."}), 404

@app.route('/vacunas/provincia/<string:provincia_nombre>', methods=['GET'])
def get_vaccination_by_province(provincia_nombre):
    """
    Endpoint: GET /vacunas/provincia/<nombre>
    Devuelve datos de vacunación simulados para la provincia/región especificada.
    Se requiere el parámetro 'año' en la URL.
    """
    # Validar que la provincia exista en nuestra lista simulada
    provincia_lower = provincia_nombre.lower()
    if provincia_lower not in [p.lower() for p in PROVINCIAS_PANAMA]:
        return jsonify({"error": f"Provincia '{provincia_nombre}' no reconocida. Provincias disponibles: {', '.join(PROVINCIAS_PANAMA)}"}), 404

    # Obtener el año de los argumentos de la URL
    year_param = request.args.get('año') # Usar request.args.get para parámetros de consulta (?año=YYYY)
    if not year_param:
        return jsonify({"error": "Se requiere el parámetro 'año' en la URL (ej. /vacunas/provincia/Panama?año=2005)."}), 400

    try:
        year = int(year_param)
    except ValueError:
        return jsonify({"error": "El 'año' debe ser un número entero válido."}), 400

    # Obtener el dato nacional para el año y simular el regional
    national_record = next((item for item in get_vaccination_data() if item['año'] == year), None)

    if not national_record:
        return jsonify({"message": f"No se encontró dato nacional de vacunación para el año {year} para simular datos provinciales."}), 404

    # Simular datos para todas las provincias en ese año y luego filtrar la solicitada
    simulated_data_for_year = simulate_regional_data(national_record)

    # Encontrar el registro específico de la provincia solicitada
    specific_prov_data = next((item for item in simulated_data_for_year if item['provincia'].lower() == provincia_lower), None)

    if specific_prov_data:
        return jsonify(specific_prov_data), 200
    else:
        # Esto no debería ocurrir si la provincia es válida y national_record existe
        return jsonify({"error": "Error interno al simular datos provinciales."}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000) # La API se ejecutará en el puerto 5000