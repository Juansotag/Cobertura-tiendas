import pandas as pd

def clean_oxxo_data(input_file, output_file):
    print(f"Leyendo datos de {input_file}...")
    df = pd.read_csv(input_file)
    
    initial_count = len(df)
    
    # Filtrar: Mantenemos solo las filas donde el nombre contiene "oxxo" (ignorando mayúsculas/minúsculas)
    # También nos aseguramos de que sea un string antes de aplicar .str.contains
    df_clean = df[df['name'].str.contains("oxxo", case=False, na=False)].copy()
    
    final_count = len(df_clean)
    removed_count = initial_count - final_count
    
    print(f"Registros iniciales: {initial_count}")
    print(f"Registros eliminados (no son OXXO): {removed_count}")
    print(f"Registros finales: {final_count}")
    
    df_clean.to_csv(output_file, index=False, encoding="utf-8-sig")
    print(f"Datos limpios guardados en: {output_file}")

if __name__ == "__main__":
    input_csv = "oxxo_bogota_amb.csv"
    output_csv = "oxxo_bogota_amb.csv" # Sobrescribimos el mismo archivo para mantener consistencia
    clean_oxxo_data(input_csv, output_csv)
