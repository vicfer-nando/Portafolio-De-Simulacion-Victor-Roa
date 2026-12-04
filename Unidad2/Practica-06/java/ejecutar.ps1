param([switch]$SoloCompilar, [switch]$Verificar, [Parameter(ValueFromRemainingArguments=$true)][string[]]$Opciones)
$ErrorActionPreference = 'Stop'
$raizProyecto = Split-Path $PSScriptRoot -Parent
Push-Location $raizProyecto
try {
    $biblioteca = 'java/lib/commons-math3-3.6.1.jar'
    if (!(Test-Path $biblioteca)) {
        New-Item -ItemType Directory -Force 'java/lib' | Out-Null
        Invoke-WebRequest 'https://repo.maven.apache.org/maven2/org/apache/commons/commons-math3/3.6.1/commons-math3-3.6.1.jar' -OutFile $biblioteca
    }
    New-Item -ItemType Directory -Force 'java/build' | Out-Null
    $fuentes = @(Get-ChildItem 'java/src/main/java/ape006/*.java' | ForEach-Object FullName)
    & javac -encoding UTF-8 -cp $biblioteca -d 'java/build' @fuentes
    if ($LASTEXITCODE -ne 0) { throw 'Falló la compilación Java' }
    if (!$SoloCompilar) {
        $clase = if ($Verificar) { 'ape006.Verificacion' } else { 'ape006.Main' }
        & java '-Dfile.encoding=UTF-8' -cp "java/build;$biblioteca" $clase @Opciones
        if ($LASTEXITCODE -ne 0) { throw 'Falló la ejecución Java' }
    }
} finally {
    Pop-Location
}
