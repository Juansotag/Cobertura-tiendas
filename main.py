# ======================================================
# IMPORTAR LIBRERÍAS
# ======================================================

import googlemaps              # Cliente oficial de Google Maps
import pandas as pd             # Manejo de datos
import numpy as np              # Para crear rangos numéricos (grilla)
import time                     # Control de tiempos (cuota API)
import json                     # Para leer el GeoJSON
import os                       # Para variables de entorno
from dotenv import load_dotenv  # Cargar .env
from tqdm import tqdm           # Barra de progreso
from shapely.geometry import shape, Point  # Para validación geográfica

# Cargar variables de entorno
load_dotenv()

# ======================================================
# CONFIGURACIÓN GENERAL
# ======================================================

API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")
# Archivos de entrada/salida
GEOJSON_FILE = "AMB.geojson"
OUTPUT_FILE = "oxxo_bogota_amb.csv"

# Resolución de búsqueda:
# No es una grilla de resultados, es solo puntos desde donde preguntamos a Google
GRID_STEP = 0.02        # ~2 km entre puntos (pocos puntos = barato)
SEARCH_RADIUS = 1500   # metros alrededor de cada punto

# Pausa entre llamadas para no quemar la cuota
SLEEP_TIME = 0.2

# ======================================================
# INICIALIZAR CLIENTE DE GOOGLE MAPS
# ======================================================

gmaps = googlemaps.Client(key=API_KEY)

# ======================================================
# CARGAR POLÍGONO Y CREAR PUNTOS DE CONSULTA
# ======================================================

print(f"Cargando polígonos desde {GEOJSON_FILE}...")
with open(GEOJSON_FILE, "r", encoding="utf-8") as f:
    geojson_data = json.load(f)

# AMB.geojson tiene un MultiPolygon
polygon_shape = shape(geojson_data["features"][0]["geometry"])
min_lng, min_lat, max_lng, max_lat = polygon_shape.bounds

print(f"Buscando en área: Lat ({min_lat:.2f} to {max_lat:.2f}), Lng ({min_lng:.2f} to {max_lng:.2f})")

# Crear grilla base basada en los límites del polígono
latitudes = np.arange(min_lat, max_lat, GRID_STEP)
longitudes = np.arange(min_lng, max_lng, GRID_STEP)

search_points = []
for lat in latitudes:
    for lng in longitudes:
        # Solo añadimos el punto si está DENTRO del polígono de AMB
        if polygon_shape.contains(Point(lng, lat)):
            search_points.append((lat, lng))

print(f"Puntos de consulta dentro de AMB: {len(search_points)}")

# ======================================================
# FUNCIÓN PARA BUSCAR OXXO CERCA DE UN PUNTO
# ======================================================

def search_oxxo(location):
    """
    location: (lat, lng)
    Devuelve todos los lugares que Google considere OXXO
    cerca de ese punto.
    """
    results = []

    response = gmaps.places_nearby(
        location=location,
        radius=SEARCH_RADIUS,
        keyword="oxxo"
    )

    results.extend(response.get("results", []))

    # Google devuelve resultados en páginas (máx ~60)
    while "next_page_token" in response:
        time.sleep(2)  # obligatorio según Google
        response = gmaps.places_nearby(
            page_token=response["next_page_token"]
        )
        results.extend(response.get("results", []))

    return results

# ======================================================
# RECOLECCIÓN DE DATOS
# ======================================================
# Aquí acumulamos TODOS los OXXO encontrados
# (habrá duplicados, eso se limpia después)

raw_data = []

for lat, lng in tqdm(search_points):
    try:
        places = search_oxxo((lat, lng))

        for p in places:
            raw_data.append({
                "name": p.get("name"),
                "lat": p["geometry"]["location"]["lat"],
                "lng": p["geometry"]["location"]["lng"],
                "place_id": p.get("place_id"),
                "address": p.get("vicinity")
            })

        time.sleep(SLEEP_TIME)

    except Exception as e:
        print("Error:", e)

# ======================================================
# LIMPIEZA FINAL (AQUÍ DESAPARECE LA GRILLA)
# ======================================================

df = pd.DataFrame(raw_data)

print("Registros brutos:", len(df))

# El place_id es único por lugar en Google
df = df.drop_duplicates(subset="place_id")

print("Registros únicos (OXXO reales):", len(df))

# URL directa para validar manualmente en Google Maps
df["google_maps_url"] = (
    "https://www.google.com/maps/place/?q=place_id:" + df["place_id"]
)

# ======================================================
# EXPORTAR DATASET FINAL
# ======================================================

df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")

print(f"Dataset final guardado en: {OUTPUT_FILE}")
