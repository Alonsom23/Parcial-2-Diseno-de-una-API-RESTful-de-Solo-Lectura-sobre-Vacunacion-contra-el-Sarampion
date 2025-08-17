import pytest
from unittest.mock import patch
import sys
import os

# Asegurarse de que el directorio padre (api_server) esté en el PATH para las importaciones
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../api_server')))

from api import app

# Datos simulados para usar en las pruebas (Mockear data_manager)
MOCK_VACCINATION_DATA = [
    {"año": 2000, "valor_porcentaje": 85.0, "indicador": "SH.IMM.MEAS", "pais": "Panamá"},
    {"año": 2001, "valor_porcentaje": 87.5, "indicador": "SH.IMM.MEAS", "pais": "Panamá"},
    {"año": 2002, "valor_porcentaje": 88.0, "indicador": "SH.IMM.MEAS", "pais": "Panamá"},
    {"año": 2010, "valor_porcentaje": 92.1, "indicador": "SH.IMM.MEAS", "pais": "Panamá"}
]

# Cliente de prueba de Flask
@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

# Mockear la función get_vaccination_data para que devuelva datos fijos
@patch('api.get_vaccination_data', return_value=MOCK_VACCINATION_DATA)
def test_get_all_vaccination_records(mock_get_data, client):
    """
    Prueba el endpoint GET /vacunas para devolver todos los registros.
    """
    response = client.get('/vacunas')
    assert response.status_code == 200
    assert response.json == MOCK_VACCINATION_DATA
    mock_get_data.assert_called_once() # Asegura que la función mockeada fue llamada

@patch('api.get_vaccination_data', return_value=MOCK_VACCINATION_DATA)
def test_get_vaccination_by_year_success(mock_get_data, client):
    """
    Prueba el endpoint GET /vacunas/<año> para un año existente.
    """
    response = client.get('/vacunas/2001')
    assert response.status_code == 200
    assert response.json == {"año": 2001, "valor_porcentaje": 87.5, "indicador": "SH.IMM.MEAS", "pais": "Panamá"}
    mock_get_data.assert_called_once()

@patch('api.get_vaccination_data', return_value=MOCK_VACCINATION_DATA)
def test_get_vaccination_by_year_not_found(mock_get_data, client):
    """
    Prueba el endpoint GET /vacunas/<año> para un año que no existe.
    """
    response = client.get('/vacunas/1999')
    assert response.status_code == 404
    assert response.json == {"message": "No se encontró registro de vacunación para el año 1999."}
    mock_get_data.assert_called_once()

@patch('api.get_vaccination_data', return_value=MOCK_VACCINATION_DATA)
def test_get_vaccination_by_province_success(mock_get_data, client):
    """
    Prueba el endpoint GET /vacunas/provincia/<nombre> con un año válido.
    Se verifica la simulación de datos provinciales.
    """
    response = client.get('/vacunas/provincia/Panama?año=2001')
    assert response.status_code == 200
    data = response.json
    assert data['provincia'] == 'Panamá'
    assert 'valor_porcentaje' in data
    assert data['año'] == 2001
    assert "nota" in data # Verifica la nota de simulación
    # Asegura que el valor simulado esté razonablemente cerca del valor nacional mockeado
    assert 87.5 * 0.95 <= data['valor_porcentaje'] <= 87.5 * 1.05
    mock_get_data.assert_called_once()

@patch('api.get_vaccination_data', return_value=MOCK_VACCINATION_DATA)
def test_get_vaccination_by_province_no_year_param(mock_get_data, client):
    """
    Prueba el endpoint GET /vacunas/provincia/<nombre> sin el parámetro 'año'.
    """
    response = client.get('/vacunas/provincia/Panama')
    assert response.status_code == 400
    assert response.json == {"error": "Se requiere el parámetro 'año' en la URL (ej. /vacunas/provincia/Panama?año=2005)."}
    # mock_get_data no debería ser llamado porque la validación ocurre antes

@patch('api.get_vaccination_data', return_value=MOCK_VACCINATION_DATA)
def test_get_vaccination_by_province_invalid_province(mock_get_data, client):
    """
    Prueba el endpoint GET /vacunas/provincia/<nombre> con una provincia inválida.
    """
    response = client.get('/vacunas/provincia/Atlantida?año=2001')
    assert response.status_code == 404
    assert "Provincia 'Atlantida' no reconocida" in response.json['error']
    # mock_get_data no debería ser llamado porque la validación ocurre antes

@patch('api.get_vaccination_data', return_value=[]) # Simular sin datos
def test_get_all_vaccination_records_empty(mock_get_data, client):
    """
    Prueba el endpoint GET /vacunas cuando no hay datos.
    """
    response = client.get('/vacunas')
    assert response.status_code == 200
    assert response.json == {"message": "No hay datos de vacunación disponibles."}
    mock_get_data.assert_called_once()