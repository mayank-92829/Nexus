# Nexus Graftcode feasibility proof

React calls the Python workflow validator through a generated npm package. A separate Python process uses the generated PyPI package to send a fresh random challenge and confirm the identity supplied by the receiver. This proof operates on one development machine.

## Reproduce on Windows x64

Run the following commands in PowerShell 7 from the repository root. The verified combination uses Gateway 1.5.2, host Python 3.14.2, caller Python 3.10.11, Node 24.22.1, and an installed Google Chrome. The launcher takes a Python 3.14 installation under the current user's local Python directory by default. Pass its absolute path through `-PythonRoot` for a different installation.

```powershell
$zip = Join-Path $env:TEMP 'nexus-gg-1.5.2-x64.zip'
New-Item -ItemType Directory -Force .runtime | Out-Null
curl.exe -fLsS https://github.com/grft-dev/graftcode-gateway/releases/download/v1.5.2/gg_windows_amd64.zip -o $zip
if ((Get-FileHash $zip).Hash -ne '0695cf5b95951d721988c645c6cd94140fe09874877ae242433919fa6f0c64ae') { throw 'Gateway digest mismatch' }
Expand-Archive $zip -DestinationPath .runtime/gg-1.5.2
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r apps/provider-agent/requirements.txt
npm.cmd ci --prefix apps/web
python -m unittest discover -s tests -v
npm.cmd run build --prefix apps/web
pwsh -NoProfile -File integrations/graftcode/verify.ps1
```

A verified archive is already unpacked in the original development workspace. The two caller packages depend on Hypertube 3.2.1. npm records the registry artifact and its integrity in the lockfile. The generated npm package declares its license as `UNKNOWN`. Review redistribution terms before bundling it for distribution.

## Open the validator

Run the following in a development shell. Keep this shell open while the Gateway runs. Use the generated user token in the form and keep the provider token server-side.

```powershell
$env:NEXUS_USER_TOKEN = [guid]::NewGuid().ToString('N')
$env:NEXUS_PROVIDER_TOKEN = [guid]::NewGuid().ToString('N')
$env:NEXUS_PROVIDER_ID = 'nexus-local-proof'
$env:NEXUS_EXPIRES_AT = [DateTimeOffset]::UtcNow.AddMinutes(15).ToUnixTimeSeconds()
Set-Clipboard -Value $env:NEXUS_USER_TOKEN
pwsh -File integrations/graftcode/start.ps1
```

In a second shell, run `npm.cmd run dev --prefix apps/web -- --host localhost --port 5173 --strictPort`, open the displayed address and paste the token. Clear the clipboard after pasting. Both clients connect to `ws://127.0.0.1:18740/ws`. The Gateway listens on all interfaces on this Windows release. Use an isolated development host or host firewall to restrict inbound access. Stop both processes after testing.

## Package generation and runtime findings

The publication command is `pwsh -File integrations/graftcode/start.ps1 -PublishOnly`. It stages the receiver source and module metadata, allows the two methods and their model types, and prints the generated install commands. Standalone publication can change the registry ID. Keep existing coordinates for the pinned contract. For a changed contract, install both newly emitted packages, inspect their signatures, update the two caller imports and rerun the proof.

- The first Windows launch failed to import `encodings`. Setting the process-local Python home, search path and native DLL path for the installed Python 3.14.2 runtime allowed the Gateway to load the receiver.
- Including only the receiver class omitted the result models. Including both result types and exposing typed Python properties produced readable fields in both generated callers.
- The JavaScript caller uses `validateWorkflow` and asynchronous field access. The Python caller uses `probe_provider` and reads properties on the returned object while its session is live.
- Running the published contract uses `--GSMU=false`. Restarting the test Gateway does not require republishing identical code. The proof separates package generation from serving calls.
- The Vite build reports browser externalization warnings for optional Node modules and an eval warning from the Hypertube dependency. Browser acceptance tests exercise the actual WebSocket path.
- Gateway 1.5.2 includes raw invocation arguments in native exception diagnostics. The serving launcher discards native output before capture. Run the launcher for calls involving credentials. Publication runs without workload credentials and retains its startup output.

The verification script starts temporary Gateways, checks browser results, exercises expired and cross-role credentials, verifies provider identity, and checks captured logs for the generated test tokens. Evidence files remain in the ignored `.runtime/proof-*` directory. Workflow order is validation output. The proof does not dispatch workloads, register GPU capacity or record billing events.

## References

- [Gateway release and asset digests](https://github.com/grft-dev/graftcode-gateway/releases/tag/v1.5.2)
- [Python receiver quick start](https://docs.graftcode.com/quick-start/expose-backend/python)
- [React caller quick start](https://docs.graftcode.com/quick-start/connect-frontend-to-backend/react)
- [Graft call authentication](https://docs.graftcode.com/how-to-guides/authenticate-graft-calls)
