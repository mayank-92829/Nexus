[CmdletBinding()]
param(
    [string]$PythonRoot = "$env:LOCALAPPDATA\Python\pythoncore-3.14-64",
    [switch]$PublishOnly,
    [switch]$Isolated
)

$ErrorActionPreference = 'Stop'
if (!$Isolated) {
    $options = @('-NoProfile','-File',$PSCommandPath,'-Isolated','-PythonRoot',$PythonRoot)
    if ($PublishOnly) { $options += '-PublishOnly' }
    & pwsh @options
    exit $LASTEXITCODE
}
$repo = (Resolve-Path "$PSScriptRoot/../..").Path
Push-Location $repo
try {
    $gateway = (Resolve-Path '.runtime/gg-1.5.2/bin/gg.exe').Path
    if (!(Test-Path "$PythonRoot/python314.dll")) { throw 'Supply the Python 3.14 x64 installation directory.' }
    $module = New-Item -ItemType Directory -Force '.runtime/receiver'
    Copy-Item -LiteralPath 'services/control-plane/receiver.py','services/control-plane/pyproject.toml' -Destination $module
    $env:PYTHONHOME = $PythonRoot
    $env:PATH = "$PythonRoot;$env:PATH"
    $env:PYTHONPATH = "$repo/.graftcode/1.5.2/Binaries/Python"
    $flags = @('--runtime','python','--modules',$module.FullName,
        '--types','receiver.NexusReceiver,receiver.ValidationResult,receiver.ProviderResult',
        '--methods','validate_workflow,probe_provider',
        '--port','18740','--httpPort','18741','--corsAllowedOrigins','http://localhost:5173')
    if ($PublishOnly) {
        $flags += '--graftOnly'
    } else {
        foreach ($name in 'NEXUS_USER_TOKEN','NEXUS_PROVIDER_TOKEN','NEXUS_EXPIRES_AT','NEXUS_PROVIDER_ID') {
            if (![Environment]::GetEnvironmentVariable($name)) { throw "Missing $name" }
        }
        $flags += @('--GSMU=false','--GV=false')
    }
    if ($PublishOnly) {
        & $gateway @flags
    } else {
        # Native exception diagnostics can contain the entire invocation payload.
        Write-Output 'Starting Nexus Gateway on port 18740.'
        & $gateway @flags 1>$null 2>$null
        if ($LASTEXITCODE) { Write-Warning "Gateway exited with code $LASTEXITCODE." }
    }
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
