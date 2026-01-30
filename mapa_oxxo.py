import pandas as pd
import folium
import json

# 1. Configuración de archivos
csv_file = "oxxo_bogota_amb.csv"
geojson_file = "AMB.geojson"
output_map = "mapa_oxxo_amb.html"

try:
    df = pd.read_csv(csv_file)
    print(f"Cargados {len(df)} tiendas OXXO para graficar.")
except Exception as e:
    print(f"Error al leer el archivo CSV: {e}")
    exit()

# 2. Crear el mapa base centrado en Bogotá
m = folium.Map(
    location=[4.65, -74.10], # Centro aproximado de Bogotá
    zoom_start=10,
    tiles="CartoDB positron"
)

# 3. Añadir el polígono del AMB al mapa para referencia
try:
    with open(geojson_file, "r", encoding="utf-8") as f:
        geojson_data = json.load(f)
    
    folium.GeoJson(
        geojson_data,
        name="Área Metropolitana de Bogotá",
        style_function=lambda x: {
            'fillColor': '#E30613',
            'color': '#E30613',
            'weight': 2,
            'fillOpacity': 0.05
        }
    ).add_to(m)
except Exception as e:
    print(f"Aviso: No se pudo cargar el polígono AMB en el mapa: {e}")

# 4. Añadir cada tienda como un punto rojo (CircleMarker)
# Se eliminó MarkerCluster por petición del usuario
for idx, row in df.iterrows():
    popup_content = f"""
    <div style="font-family: Arial; width: 180px;">
        <h4 style="margin: 0; color: #E30613;">OXXO</h4>
        <p><b>{row['name']}</b></p>
        <p style="font-size: 11px; color: #555;">{row['address']}</p>
        <a href="{row['google_maps_url']}" target="_blank" style="color: #0078ff; font-size: 11px;">Ver en Google Maps</a>
    </div>
    """
    
    folium.CircleMarker(
        location=[row['lat'], row['lng']],
        radius=4,
        color='#E30613',           # Rojo Oxxo
        fill=True,
        fill_color='#E30613',
        fill_opacity=0.8,
        popup=folium.Popup(popup_content, max_width=250),
        tooltip=row['name']
    ).add_to(m)

# 5. Guardar el mapa
m.save(output_map)

print(f"¡Mapa (sin clusters) generado con éxito! Abre '{output_map}' para verlo.")
