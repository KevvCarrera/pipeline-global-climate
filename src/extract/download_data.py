import kagglehub
import shutil
import os
import glob

print("Descargando dataset con kagglehub...")
# Download latest version
path = kagglehub.dataset_download("sergionefedov/global-climate-and-energy-transition-2000-2026")

print("Ruta original del dataset:", path)

# Buscar los archivos CSV descargados y moverlos a data/raw
csv_files = glob.glob(os.path.join(path, "*.csv"))

if not csv_files:
    print("No se encontraron archivos CSV en la ruta descargada.")
else:
    # Asegurar que el directorio de destino existe
    os.makedirs(os.path.join("data", "raw"), exist_ok=True)
    
    for file_path in csv_files:
        file_name = os.path.basename(file_path)
        dest_path = os.path.join("data", "raw", file_name)
        shutil.copy(file_path, dest_path)
        print(f"Archivo copiado exitosamente a: {dest_path}")
