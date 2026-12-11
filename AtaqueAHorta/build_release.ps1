<#
.SYNOPSIS
    Script único de build e release automatizada do Ataque à Horta (Windows .exe + .zip + GitHub Release).
.EXAMPLE
    .\build_release.ps1 -Version "v4.0.0"
    .\build_release.ps1 -Version "v4.0.0" -Publish
#>
param(
    [string]$Version = "v4.0.0",
    [switch]$Publish
)

$ErrorActionPreference = "Stop"
$RootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $RootDir

$PythonExe = Join-Path $RootDir ".venv\Scripts\python.exe"
if (-not (Test-Path $PythonExe)) {
    throw "Ambiente virtual não encontrado em $PythonExe. Crie a .venv antes de gerar o build."
}

Write-Host "[1/4] Verificando sintaxe de todos os módulos Python..." -ForegroundColor Cyan
$PyFiles = Get-ChildItem -Path $RootDir -Filter "*.py" | Where-Object { $_.Name -ne "setup.py" } | ForEach-Object { $_.FullName }
& $PythonExe -m py_compile $PyFiles
if ($LASTEXITCODE -ne 0) {
    throw "Falha na compilação de sintaxe (py_compile)."
}

Write-Host "[2/4] Verificando PyInstaller e gerando AtaqueAHorta.exe..." -ForegroundColor Cyan
& $PythonExe -m PyInstaller --version 2>$null | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host "PyInstaller não encontrado na .venv — instalando..." -ForegroundColor Yellow
    & $PythonExe -m pip install pyinstaller
    if ($LASTEXITCODE -ne 0) { throw "Falha ao instalar PyInstaller." }
}

& $PythonExe -m PyInstaller --noconfirm --clean "AtaqueAHorta.spec"
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller falhou ao gerar o executável."
}

$DistExe = Join-Path $RootDir "dist\AtaqueAHorta.exe"
$LocalExe = Join-Path $RootDir "AtaqueAHorta.exe"
if (-not (Test-Path $DistExe)) {
    throw "Executável esperado não encontrado em $DistExe."
}
Copy-Item -Path $DistExe -Destination $LocalExe -Force

Write-Host "[3/4] Empacotando release ZIP ($Version)..." -ForegroundColor Cyan
$ZipName = "AtaqueAHorta-$Version-Windows.zip"
$ZipPath = Join-Path $RootDir "dist\$ZipName"
if (Test-Path $ZipPath) { Remove-Item $ZipPath -Force }
Compress-Archive -Path $DistExe -DestinationPath $ZipPath -CompressionLevel Optimal
Write-Host "Build pronto: $LocalExe" -ForegroundColor Green
Write-Host "Pacote ZIP:   $ZipPath" -ForegroundColor Green

if ($Publish) {
    Write-Host "[4/4] Publicando GitHub Release $Version via gh CLI..." -ForegroundColor Cyan
    $gh = Get-Command gh -ErrorAction SilentlyContinue
    if (-not $gh) {
        throw "GitHub CLI (gh) não está instalado no PATH. Instale ou faça upload manual de $ZipPath."
    }
    & gh release create $Version $ZipPath --title "Ataque à Horta $Version" --notes "Release automatizada $Version gerada via build_release.ps1."
    if ($LASTEXITCODE -ne 0) {
        throw "Falha ao criar release $Version no GitHub."
    }
    Write-Host "Release $Version publicada com sucesso!" -ForegroundColor Green
} else {
    Write-Host "[4/4] Publicação ignorada (passe -Publish para criar a Release no GitHub)." -ForegroundColor Yellow
}
