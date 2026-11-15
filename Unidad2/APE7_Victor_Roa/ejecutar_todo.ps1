param(
    [long]$Semilla = 42,
    [int]$Repeticiones = 5,
    [int]$Calentamientos = 5
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$env:PYTHONIOENCODING = 'utf-8'

function Ejecutar-Etapa {
    param([string]$Nombre, [string]$Programa, [string[]]$Argumentos)
    Write-Host "`n>>> $Nombre"
    & $Programa @Argumentos | Tee-Object -FilePath (Join-Path $PSScriptRoot "resultados/logs/$Nombre.txt")
    if ($LASTEXITCODE -ne 0) { throw "Fallo en $Nombre (codigo $LASTEXITCODE)." }
}

Push-Location -LiteralPath $PSScriptRoot
try {
    if ($Semilla -lt 0 -or $Semilla -ge 4294967296) { throw 'Semilla fuera de [0, 2^32).' }
    if ($Repeticiones -lt 5 -or $Calentamientos -lt 5) { throw 'Se requieren al menos cinco repeticiones y calentamientos.' }
    foreach ($Herramienta in @('python', 'java', 'javac')) {
        if (-not (Get-Command $Herramienta -ErrorAction SilentlyContinue)) { throw "No se encontro $Herramienta en PATH." }
    }
    New-Item -ItemType Directory -Force 'resultados/logs', 'resultados/graficos', 'java/bin' | Out-Null
    if (Test-Path -LiteralPath 'resultados/logs/resumen_ejecucion.txt') {
        Remove-Item -LiteralPath 'resultados/logs/resumen_ejecucion.txt'
    }
    if (-not (Test-Path -LiteralPath '.venv/Scripts/python.exe')) {
        Ejecutar-Etapa 'crear_entorno' 'python' @('-m', 'venv', '.venv')
    }
    $PythonLocal = Join-Path $PSScriptRoot '.venv/Scripts/python.exe'
    Ejecutar-Etapa 'dependencias' $PythonLocal @('-m', 'pip', 'install', '--disable-pip-version-check', '-r', 'python/requirements.txt')
    Ejecutar-Etapa 'pruebas_python' $PythonLocal @('python/test_monte_carlo.py')
    Ejecutar-Etapa 'ejecucion_python' $PythonLocal @('python/main.py', '--semilla', "$Semilla", '--repeticiones', "$Repeticiones", '--calentamientos', "$Calentamientos")
    $Fuentes = @(Get-ChildItem -LiteralPath 'java/src' -Filter '*.java' | ForEach-Object { $_.FullName })
    Ejecutar-Etapa 'compilacion_java' 'javac' (@('-encoding', 'UTF-8', '-d', 'java/bin') + $Fuentes)
    Ejecutar-Etapa 'pruebas_java' 'java' @('-cp', 'java/bin', 'Pruebas')
    Ejecutar-Etapa 'ejecucion_java' 'java' @('-cp', 'java/bin', 'Main', '--semilla', "$Semilla", '--repeticiones', "$Repeticiones", '--calentamientos', "$Calentamientos")
    Ejecutar-Etapa 'comparacion' $PythonLocal @('comparar_resultados.py')
    Ejecutar-Etapa 'pruebas_integracion' $PythonLocal @('python/test_integracion.py')
    Ejecutar-Etapa 'graficos' $PythonLocal @('python/graficos.py')
    Ejecutar-Etapa 'experimento_semillas' $PythonLocal @('python/experimento_semillas.py')
    Ejecutar-Etapa 'documentacion' $PythonLocal @('generar_documentacion.py')
    Ejecutar-Etapa 'verificacion_entrega' $PythonLocal @('verificar_entrega.py')
    'EJECUCION COMPLETA: CORRECTA. Pruebas, Java, validacion, graficos y documentos verificados.' |
        Tee-Object -FilePath 'resultados/logs/resumen_ejecucion.txt'
} catch {
    Write-Error "Se detuvo la ejecucion: $_"
    exit 1
} finally {
    Pop-Location
}
