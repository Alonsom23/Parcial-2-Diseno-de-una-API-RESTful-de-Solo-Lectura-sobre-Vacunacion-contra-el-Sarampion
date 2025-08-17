# Diseño de una API RESTful de Solo Lectura sobre Vacunación contra el Sarampión

Este proyecto implementa una API RESTful de solo lectura (`GET-only`) para consultar datos históricos sobre la cobertura de vacunación contra el sarampión (`SH.IMM.MEAS`) en niños de 12 a 23 meses en Panamá. Los datos provienen de la API del Banco Mundial.

## Características

* **API RESTful (GET-only)**: Implementada con Flask.
* **Fuente de Datos**: Consume la API del Banco Mundial para el indicador `SH.IMM.MEAS` para Panamá.
* **Respuestas JSON**: Todos los endpoints devuelven datos en formato JSON.
* **Endpoints:**
    * `GET /vacunas`: Retorna todos los registros históricos disponibles.
    * `GET /vacunas/<año>`: Retorna el registro de un año específico (ej. `/vacunas/2001`).
    * `GET /vacunas/provincia/<nombre>?año=<año>`: Retorna datos de vacunación simulados para una provincia o región específica en un año dado. (Nota: La API del Banco Mundial no ofrece datos provinciales directos para este indicador; estos datos son simulados para cumplir con el requisito).
* **Manejo de Errores**: Códigos de estado HTTP apropiados (200, 400, 404, 500).
* **Modularización**: Código organizado en módulos `api.py` y `data_manager.py`.
* **Pruebas Unitarias**: Incluye pruebas para los endpoints de la API usando `pytest`.

## Requisitos

* Python 3.x
* Acceso a Internet (para la API del Banco Mundial)

## Instalación

1.  Clona este repositorio o descarga la carpeta `tar12`.
2.  Navega a la carpeta `tar12/` en tu terminal.
3.  Crea un entorno virtual (opcional pero recomendado):
    ```bash
    python -m venv venv
    # Windows
    .\venv\Scripts\Activate
    # macOS/Linux
    source venv/bin/activate
    ```
4.  Instala las dependencias:
    ```bash
    pip install -r requirements.txt
    ```
5.  Crea un archivo `.env` en la carpeta `api_server/` con el siguiente contenido:
    ```env
    WORLD_BANK_API_BASE_URL=[https://api.worldbank.org/v2/](https://api.worldbank.org/v2/)
    ```

## Cómo Ejecutar la API

1.  Asegúrate de estar en la carpeta **`tar12/api_server/`** en tu terminal.
2.  Activa tu entorno virtual (si lo creaste).
3.  Ejecuta la aplicación Flask:
    ```bash
    flask run
    ```
    La API se ejecutará por defecto en `http://127.0.0.1:5000/`.

## Endpoints de la API

* **`GET http://127.0.0.1:5000/vacunas`**: Obtener todos los registros.
* **`GET http://127.0.0.1:5000/vacunas/<año>`**: Obtener el registro de un año específico (ej. `http://127.0.0.1:5000/vacunas/2001`).
* **`GET http://127.0.0.1:5000/vacunas/provincia/<nombre>?año=<año>`**: Obtener datos simulados por provincia/región para un año específico (ej. `http://127.0.0.1:5000/vacunas/provincia/Panama?año=2005`).
    * Provincias disponibles para simulación: Bocas del Toro, Coclé, Colón, Chiriquí, Darién, Herrera, Los Santos, Panamá, Veraguas, Emberá, Guna Yala, Ngäbe-Buglé.

## Cómo Ejecutar las Pruebas Unitarias

1.  Asegúrate de estar en la raíz de la carpeta **`tar12/`** en tu terminal.
2.  Activa tu entorno virtual (si lo creaste).
3.  Ejecuta `pytest`:
    ```bash
    pytest
    ```

## Notas de Implementación

* Los datos provinciales son **simulados** porque la API del Banco Mundial no proporciona este nivel de granularidad para el indicador `SH.IMM.MEAS`. La simulación introduce una pequeña variación aleatoria sobre el valor nacional para hacerlos más "realistas".
* Se utiliza un mecanismo de caché simple (`_cached_data`) en `data_manager.py` para evitar realizar llamadas repetidas a la API del Banco Mundial en cada solicitud a la API local. Los datos se cargan solo la primera vez que se solicitan.