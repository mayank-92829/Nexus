# Nexus

Nexus is an agent orchestration and distributed compute project. Its first milestone exercises a real React-to-Python integration and an authenticated Python provider call over Graftcode Gateway.

## Repository structure

- [`services/control-plane`](services/control-plane/receiver.py) — Python receiver exposing workflow validation and provider challenge verification
- [`apps/web`](apps/web/src/main.tsx) — React + TypeScript + Vite frontend caller and Playwright acceptance tests
- [`apps/provider-agent`](apps/provider-agent/probe.py) — Python provider agent proof
- [`integrations/graftcode`](integrations/graftcode/README.md) — Windows PowerShell launchers and end-to-end verification scripts
- [`tests`](tests/test_receiver.py) — Python unit tests for the control-plane receiver
- [`docs`](docs/superpowers/specs/2026-12-05-graftcode-feasibility-design.md) — Architecture specs and implementation plans

## Quick start

Follow the [Windows setup and verification guide](integrations/graftcode/README.md) to install the Graftcode Gateway, set up the Python and Node dependencies, open the validator UI, or run the full lifecycle test:

- **Unit tests:** `python -m unittest discover -s tests -v`
- **Web build:** `npm.cmd run build --prefix apps/web`
- **Full verification:** `pwsh -NoProfile -File integrations/graftcode/verify.ps1`

The browser takes a workflow containing node IDs and directed edges and displays its deterministic execution order. The provider verifies a fresh challenge against the same Python receiver.

## Source

- [Python receiver](services/control-plane/receiver.py)
- [React caller](apps/web/src/main.tsx)
- [Provider proof](apps/provider-agent/probe.py)
- [Phase 1 design](docs/superpowers/specs/2026-12-05-graftcode-feasibility-design.md)
