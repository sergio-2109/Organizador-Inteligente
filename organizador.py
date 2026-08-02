import time
import os
import shutil
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from colorama import Fore, init

init(autoreset=True)

# 📥 Detecta automáticamente las carpetas del usuario actual (Windows, Mac o Linux)
USER_PROFILE = Path.home()
DOWNLOADS = USER_PROFILE / "Downloads"
BASE = USER_PROFILE / "Desktop" / "ORGANIZADOR2.0"

def mover_con_reintentos(origen, destino, reintentos=5, espera=2):
    """Sigue intentando mover el archivo si está bloqueado por una descarga en curso."""
    for i in range(reintentos):
        try:
            shutil.move(origen, destino)
            return True
        except (PermissionError, OSError):
            time.sleep(espera)
    return False

def organizar(ruta_archivo):
    ruta_archivo = Path(ruta_archivo)
    
    if not ruta_archivo.is_file():
        return

    nombre_archivo = ruta_archivo.name
    nombre_lower = nombre_archivo.lower()

    # 🚫 Ignorar archivos temporales
    if nombre_lower.endswith((".tmp", ".crdownload", ".part")):
        return

    # Clasificación por extensión
    if nombre_lower.endswith((".jpg", ".png", ".jpeg", ".gif")):
        carpeta = "jpg"
    elif nombre_lower.endswith((".zip", ".rar", ".7z")):
        carpeta = "zips"
    elif nombre_lower.endswith((".txt", ".doc", ".docx", ".pdf")):
        carpeta = "documentos"
    elif nombre_lower.endswith((".pkg", ".cia", ".iso")):
        carpeta = "juegos-discos"
    elif nombre_lower.endswith((".srt",)):
        carpeta = "subtitulos"
    elif nombre_lower.endswith((".mp4", ".mkv", ".avi")):
        carpeta = "videos"
    elif nombre_lower.endswith((".mp3", ".wav")):
        carpeta = "mp3"
    elif nombre_lower.endswith((".torrent",)):
        carpeta = "torrent"
    elif nombre_lower.endswith((".exe", ".msi")):
        carpeta = "installers"
    else:
        carpeta = "otros"

    # CREACIÓN DE CARPETA: os.makedirs solo la crea si NO existe previa
    destino_dir = BASE / carpeta
    os.makedirs(destino_dir, exist_ok=True)

    destino_final = destino_dir / nombre_archivo

    print(Fore.WHITE + f"ARCHIVO: {nombre_archivo}")
    print(Fore.WHITE + f"DESTINO: {destino_dir}")

    exito = mover_con_reintentos(ruta_archivo, destino_final)
    if exito:
        print(Fore.CYAN + f"📦 Movido correctamente: {nombre_archivo} → {carpeta}\n")
    else:
        print(Fore.RED + f"❌ No se pudo mover '{nombre_archivo}' (en uso o sin permisos)\n")

def organizar_todo():
    if DOWNLOADS.exists():
        for archivo in DOWNLOADS.iterdir():
            if archivo.is_file():
                organizar(archivo)

class Handler(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory:
            time.sleep(1)
            organizar(event.src_path)

if __name__ == "__main__":
    organizar_todo()
    print(Fore.GREEN + "✔ Limpieza inicial completada")

    observer = Observer()
    observer.schedule(Handler(), str(DOWNLOADS), recursive=False)
    observer.start()

    print(Fore.GREEN + r"""
_____________________________________________________________________
|  _  | ___ \  __ \ / _ \ | \ | |_   _|___  / / _ \|  _  \  _  | ___ \
| | | | |_/ / |  \// /_\ \|  \| | | |    / / / /_\ \ | | | | | | |_/ /
| | | |    /| | __ |  _  || . ` | | |   / /  |  _  | | | | | | |    / 
\ \_/ / |\ \| |_\ \| | | || |\  |_| |_./ /___| | | | |/ /\ \_/ / |\ \ 
 \___/\_| \_|\____/\_| |_/\_| \_/\___/\_____/\_| |_/___/  \___/\_| \_|
                                                                     """)
    print(Fore.GREEN + "=" * 40)
    print(Fore.CYAN + "📂 ORGANIZADOR INTELIGENTE")
    print(Fore.GREEN + "=" * 40)
    print(Fore.YELLOW + f"📥 Vigilando: {DOWNLOADS}")
    print(Fore.YELLOW + f"📂 Destino: {BASE}")
    print(Fore.GREEN + "=" * 40)
    print(Fore.LIGHTGREEN_EX + "✔ Organizador activo")
    print(Fore.GREEN + "=" * 40)

    try:
        while True:
            time.sleep(5)
    except KeyboardInterrupt:
        observer.stop()

    observer.join()