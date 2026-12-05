# Run from a normal Windows PowerShell 7 session after installing both callers.
param([switch]$Isolated)
$ErrorActionPreference = 'Stop'
if (!$Isolated) {
    & pwsh -NoProfile -File $PSCommandPath -Isolated
    exit $LASTEXITCODE
}
$repo = (Resolve-Path "$PSScriptRoot/../..").Path
$run = New-Item -ItemType Directory (Join-Path $repo ".runtime/proof-$([Guid]::NewGuid().ToString('N'))")
$env:NEXUS_USER_TOKEN = [Guid]::NewGuid().ToString('N')
$env:NEXUS_PROVIDER_TOKEN = [Guid]::NewGuid().ToString('N')
$env:NEXUS_PROVIDER_ID = 'nexus-local-proof'
$env:NO_PROXY = 'localhost,127.0.0.1'

function Start-ProofGateway([string]$stage, [int]$lifetime) {
    $env:NEXUS_EXPIRES_AT = [DateTimeOffset]::UtcNow.AddMinutes($lifetime).ToUnixTimeSeconds()
    $script:server = Start-Process pwsh -ArgumentList @('-NoProfile','-File','integrations/graftcode/start.ps1') -WorkingDirectory $repo -WindowStyle Hidden -PassThru -RedirectStandardOutput "$run/$stage.out" -RedirectStandardError "$run/$stage.err"
    $deadline = [DateTime]::UtcNow.AddMinutes(4)
    do {
        if ($server.HasExited) { throw "Gateway exited during $stage. Inspect $run." }
        if (Get-NetTCPConnection -State Listen -LocalPort 18740 -ErrorAction SilentlyContinue) { return }
        Start-Sleep -Milliseconds 500
    } while ([DateTime]::UtcNow -lt $deadline)
    throw "Gateway readiness timed out during $stage"
}

function Stop-ProofGateway {
    if ($script:server -and !$script:server.HasExited) {
        $script:server.Kill($true)
        $script:server.WaitForExit()
    }
}

function Test-Browser([string]$stage) {
    Push-Location "$repo/apps/web"
    try {
        & npx.cmd --no-install playwright test --reporter=line *> "$run/browser-$stage.log"
        if ($LASTEXITCODE) { throw "Browser tests failed during $stage. Inspect $run." }
    } finally { Pop-Location }
}

function Test-Provider([string]$stage, [string]$scriptPath) {
    & "$repo/.venv/Scripts/python.exe" "$repo/$scriptPath" *> "$run/provider-$stage.log"
    if ($LASTEXITCODE) { throw "Provider tests failed during $stage. Inspect $run." }
}

try {
    if (Get-NetTCPConnection -State Listen -LocalPort 18740 -ErrorAction SilentlyContinue) { throw 'Port 18740 is already in use.' }
    $env:NEXUS_PROOF_STATE = 'disconnected'
    Test-Browser 'disconnected'
    $env:NEXUS_PROOF_STATE = 'expired'
    Start-ProofGateway 'expired' -1
    Test-Browser 'expired'
    Test-Provider 'expired' 'tests/provider_auth.py'
    Stop-ProofGateway
    $env:NEXUS_PROOF_STATE = ''
    Start-ProofGateway 'recovered' 10
    Test-Browser 'recovered'
    Test-Provider 'identity' 'apps/provider-agent/probe.py'
    Test-Provider 'rejections' 'tests/provider_auth.py'
    $env:NEXUS_RECOVERY_DIR = $run.FullName
    $recovery = Start-Process npx.cmd -ArgumentList '--no-install playwright test recovery.spec.ts --reporter=line' -WorkingDirectory "$repo/apps/web" -WindowStyle Hidden -PassThru -RedirectStandardOutput "$run/reconnect.log" -RedirectStandardError "$run/reconnect.err"
    try {
        foreach ($signal in 'connected','disconnected') {
            $deadline = [DateTime]::UtcNow.AddSeconds(60)
            while (!(Test-Path "$run/$signal")) {
                if ($recovery.HasExited -or [DateTime]::UtcNow -gt $deadline) { throw "Recovery test failed before $signal" }
                Start-Sleep -Milliseconds 250
            }
            if ($signal -eq 'connected') {
                Stop-ProofGateway
                New-Item -ItemType File "$run/stopped" | Out-Null
            } else {
                Start-ProofGateway 'restarted' 10
                New-Item -ItemType File "$run/restarted" | Out-Null
            }
        }
        if (!$recovery.WaitForExit(60000) -or $recovery.ExitCode -ne 0) { throw 'Same-page recovery failed' }
    } finally {
        if (!$recovery.HasExited) { $recovery.Kill($true) }
    }
    Write-Output "Browser and provider checks passed. Evidence in $run"
} finally {
    Stop-ProofGateway
    $leaked = Get-ChildItem $run -File | Select-String -SimpleMatch -Pattern @($env:NEXUS_USER_TOKEN,$env:NEXUS_PROVIDER_TOKEN) -Quiet
    Remove-Item Env:NEXUS_USER_TOKEN,Env:NEXUS_PROVIDER_TOKEN,Env:NEXUS_EXPIRES_AT,Env:NEXUS_PROVIDER_ID,Env:NEXUS_PROOF_STATE -ErrorAction SilentlyContinue
    if ($leaked) { throw "A captured proof log contained a temporary credential. Keep $run private." }
}
