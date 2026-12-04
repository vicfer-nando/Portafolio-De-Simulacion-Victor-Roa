param([string]$Python = '.venv/Scripts/python.exe')
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    New-Item -ItemType Directory -Force 'resultados' | Out-Null
    & $Python -X utf8 python/verificar.py | Tee-Object 'resultados/verificacion_python.txt'
    if ($LASTEXITCODE -ne 0) { throw 'Fallaron las pruebas Python' }
    & $Python -X utf8 python/main.py
    if ($LASTEXITCODE -ne 0) { throw 'Fallo Python' }
    & powershell -NoProfile -ExecutionPolicy Bypass -File java/ejecutar.ps1 -Verificar | Tee-Object 'resultados/verificacion_java.txt'
    if ($LASTEXITCODE -ne 0) { throw 'Fallaron las pruebas Java' }
    & powershell -NoProfile -ExecutionPolicy Bypass -File java/ejecutar.ps1
    if ($LASTEXITCODE -ne 0) { throw 'Fallo Java' }
    & cmd /c 'java -version 2>&1' | Set-Content -Encoding UTF8 'resultados/entorno_java.txt'
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo consultar la version Java' }
    & $Python -X utf8 comparar_resultados.py
    if ($LASTEXITCODE -ne 0) { throw 'Fallo la comparacion' }
} finally {
    Pop-Location
}
