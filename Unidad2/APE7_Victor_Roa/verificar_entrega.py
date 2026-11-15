"""Verificación de artefactos reales, enlaces e integridad del documento original."""

import hashlib
from pathlib import Path
import re
from urllib.parse import unquote

from PIL import Image

from comparar_resultados import comparar

RAIZ = Path(__file__).resolve().parent
HASH_PDF = "115d37312efca352d7dcb73b702b2d354e61fd06af75fad970c373f9dd944dab"


def verificar():
    pdf = RAIZ / "ape_guia simulacion semana 7-signed.pdf"
    if hashlib.sha256(pdf.read_bytes()).hexdigest() != HASH_PDF:
        raise ValueError("El PDF original ha cambiado.")
    comparar(RAIZ / "resultados")
    nombres = ["simulacion_monte_carlo.png", "convergencia_pi.png", "error_absoluto.png", "comparacion_tiempos.png"]
    for nombre in nombres:
        with Image.open(RAIZ / "resultados/graficos" / nombre) as imagen:
            imagen.load()
            if imagen.width < 1000 or imagen.height < 1000:
                raise ValueError(f"Resolución insuficiente: {nombre}")
    for nombre in ("README.md", "documentos/informe_resultados.md", "documentos/guion_video_demostracion.md"):
        ruta = RAIZ / nombre
        texto = ruta.read_text(encoding="utf-8")
        if any(ord(caracter) < 32 and caracter not in "\n\r\t" for caracter in texto):
            raise ValueError(f"Caracteres de control en {nombre}")
        if len(texto) < 1000:
            raise ValueError(f"Documento incompleto: {nombre}")
        for destino in re.findall(r'\]\(([^)]+)\)', texto):
            if "://" in destino or destino.startswith("#"):
                continue
            if not (ruta.parent / unquote(destino.split("#")[0])).exists():
                raise ValueError(f"Enlace inexistente en {nombre}: {destino}")
    requeridos = ["python/main.py", "python/generador.py", "python/monte_carlo.py", "python/graficos.py",
                  "python/test_monte_carlo.py", "python/requirements.txt", "ejecutar_todo.ps1", "ejecutar_todo.sh",
                  "java/src/Main.java", "java/src/Generador.java", "java/src/MonteCarlo.java", "java/src/Resultado.java",
                  "resultados/logs/pruebas_python.txt", "resultados/logs/pruebas_java.txt",
                  "resultados/entorno_python.json", "resultados/entorno_java.txt",
                  "resultados/experimento_semillas.csv", "resultados/resumen_semillas.csv"]
    for nombre in requeridos:
        ruta = RAIZ / nombre
        if not ruta.is_file() or ruta.stat().st_size == 0:
            raise ValueError(f"Archivo ausente o vacío: {nombre}")
    texto = ("VERIFICACIÓN DE ENTREGA: CORRECTA\n"
             "PDF original: SHA-256 intacto.\n"
             "CSV de resultados, secuencias y mediciones: validación cruzada correcta.\n"
             "Cuatro PNG válidos y de resolución suficiente.\n"
             "README, informe y guion: presentes; enlaces relativos válidos.\n"
             "Archivos fuente, scripts y evidencias: presentes.\n"
             "La inspección visual de los gráficos se documenta por separado; este verificador comprueba archivos e integridad.\n")
    (RAIZ / "resultados/verificacion_entrega.txt").write_text(texto, encoding="utf-8")
    print(texto)


if __name__ == "__main__":
    verificar()
