import requests
import os
from dotenv import load_dotenv

load_dotenv() # Carga las variables de entorno del archivo .env

WORLD_BANK_API_BASE_URL = os.getenv('WORLD_BANK_API_BASE_URL', 'https://api.worldbank.org/v2/')
COUNTRY_CODE = 'PA' # Panamá
INDICATOR_CODE = 'SH.IMM.MEAS' # Cobertura de vacunación contra el sarampión (12-23 meses)

def fetch_vaccination_data():
    """
    Obtiene los datos históricos de vacunación contra el sarampión para Panamá
    desde la API del Banco Mundial.
    """
    # Solicita todos los datos disponibles para el indicador y país
    # Usamos per_page=500 para asegurarnos de obtener todos los registros históricos
    url = f"{WORLD_BANK_API_BASE_URL}country/{COUNTRY_CODE}/indicator/{INDICATOR_CODE}?format=json&per_page=500"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status() # Lanza un HTTPError para códigos de estado 4xx/5xx
        data = response.json()

        if not data or len(data) < 2 or 'message' in data[0]:
            print(f"Advertencia: No se encontraron datos o hubo un error en la API del Banco Mundial. Respuesta: {data}")
            return []

        # Los datos reales están en el segundo elemento de la lista de respuesta
        records = data[1]

        processed_data = []
        for record in records:
            if record.get('date') and record.get('value') is not None:
                try:
                    year = int(record['date'])
                    value = float(record['value'])
                    processed_data.append({
                        'año': year,
                        'valor_porcentaje': round(value, 2), # Redondear a 2 decimales
                        'indicador': record.get('indicator', {}).get('value', INDICATOR_CODE),
                        'pais': record.get('country', {}).get('value', 'Panamá')
                    })
                except (ValueError, TypeError) as e:
                    print(f"Advertencia: No se pudo procesar el registro con fecha '{record.get('date')}' y valor '{record.get('value')}'. Error: {e}")
                    continue

        # Ordenar por año de forma ascendente
        processed_data.sort(key=lambda x: x['año'])
        return processed_data

    except requests.exceptions.RequestException as e:
        print(f"Error de conexión o HTTP al obtener datos del Banco Mundial: {e}")
        return None
    except ValueError as e: # Para errores en response.json() si no es JSON válido
        print(f"Error al decodificar JSON de la API del Banco Mundial: {e}")
        return None