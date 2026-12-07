$ErrorActionPreference = 'Stop'

$raiz = Split-Path -Parent $PSScriptRoot
$python = Join-Path $raiz '.venv\Scripts\python.exe'
$frontend = Join-Path $raiz 'frontend'
$npm = (Get-Command npm.cmd -ErrorAction Stop).Source
$servicios = @(
    @{ Nombre = 'Auth'; Puerto = 18001; Proyecto = 'auth_service' },
    @{ Nombre = 'Finance'; Puerto = 18002; Proyecto = 'finance_service' },
    @{ Nombre = 'Community'; Puerto = 18003; Proyecto = 'community_service' }
)

if (-not (Test-Path -LiteralPath $python)) { throw 'No se encontro el entorno virtual .venv.' }
if (-not (Test-Path -LiteralPath (Join-Path $raiz '.env'))) { throw 'Falta el archivo .env de EdifiCare.' }
if (-not (Test-Path -LiteralPath (Join-Path $frontend 'node_modules\vite'))) { throw 'Faltan dependencias del frontend; ejecute npm.cmd ci en frontend.' }

foreach ($puerto in @(18001, 18002, 18003, 5173)) {
    $sonda = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, $puerto)
    try { $sonda.Start() } catch { throw "El puerto $puerto esta ocupado. Libere el puerto antes de continuar; no se modifico el proceso existente." } finally { $sonda.Stop() }
}

Push-Location $raiz
try {
    & docker compose up -d postgres
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo iniciar PostgreSQL con Docker Compose.' }
    $salud = ''
    for ($intento = 0; $intento -lt 30; $intento++) {
        $salud = & docker inspect --format '{{.State.Health.Status}}' edificare-postgres 2>$null
        if ($LASTEXITCODE -eq 0 -and $salud -eq 'healthy') { break }
        Start-Sleep -Seconds 2
    }
    if ($salud -ne 'healthy') { throw 'PostgreSQL no alcanzo el estado healthy.' }

    foreach ($servicio in $servicios) {
        $manage = Join-Path $raiz "backend\$($servicio.Proyecto)\manage.py"
        Start-Process -FilePath $python -ArgumentList @("`"$manage`"", 'runserver', "127.0.0.1:$($servicio.Puerto)", '--noreload') -WorkingDirectory $raiz -WindowStyle Hidden | Out-Null
    }
    Start-Process -FilePath $npm -ArgumentList @('run', 'dev', '--', '--host', 'localhost', '--port', '5173', '--strictPort') -WorkingDirectory $frontend -WindowStyle Hidden | Out-Null

    $comprobaciones = @(
        @{ Nombre = 'Auth'; Url = 'http://127.0.0.1:18001/health/' },
        @{ Nombre = 'Finance'; Url = 'http://127.0.0.1:18002/health/' },
        @{ Nombre = 'Community'; Url = 'http://127.0.0.1:18003/health/' },
        @{ Nombre = 'Frontend'; Url = 'http://localhost:5173/' }
    )
    foreach ($comprobacion in $comprobaciones) {
        $respuesta = $null
        for ($intento = 0; $intento -lt 30; $intento++) {
            try { $respuesta = Invoke-WebRequest -Uri $comprobacion.Url -UseBasicParsing -TimeoutSec 2; if ($respuesta.StatusCode -eq 200) { break } } catch { Start-Sleep -Seconds 1 }
        }
        if (-not $respuesta -or $respuesta.StatusCode -ne 200) { throw "No responde HTTP 200: $($comprobacion.Nombre) ($($comprobacion.Url))." }
        Write-Host "$($comprobacion.Nombre): HTTP $($respuesta.StatusCode) - $($comprobacion.Url)"
    }
    Write-Host 'EdifiCare esta disponible. Los servidores permanecen activos.'
} finally {
    Pop-Location
}
