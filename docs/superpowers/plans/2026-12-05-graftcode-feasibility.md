# Graftcode feasibility implementation plan

> For agentic workers, execute task by task with Superpowers executing-plans or subagent-driven-development. Check off a step only after collecting its evidence.

**Goal** — Validate a workflow from React and authenticate a separate Python provider through clients generated from the same live Nexus receiver.

**Architecture** — One local Gateway hosts a Python module. Each caller installs its own generated package. The receiver handles validation and credential checks. React and the provider display the actual invocation result.

**Tech stack** — Python standard library, Graftcode Gateway, React, Vite and Playwright. Use standalone Gateway publication. Windows x64 is the first target.

**Spec** — [Approved design](../specs/2026-12-05-graftcode-feasibility-design.md)

## Global constraints

Expose only the two approved methods. Keep call credentials transient on clients and outside recorded evidence. Read package coordinates, method names and configuration from the running Gateway. No GPU, cloud inference or persistence is required.

## Review focus

Test lexical ordering when a newly ready node sorts before an already ready node. Reject empty graphs, unknown endpoints, cycles and malformed edges. Authenticate even when the payload is malformed. Check role isolation in both directions. After a Gateway restart, recheck registry coordinates and distinguish connection errors from validation failures.

## Task 1 — Python receiver

- [ ] In `tests/test_receiver.py`, specify the graph as JSON with `nodes` containing strings and `edges` containing source/target pairs. Assert the graph with nodes C, B, A and edge A→B produces A, B, C. Cover fork/join, empty graphs, duplicate nodes, malformed JSON, malformed edges, unknown endpoints and cycles.
- [ ] Specify missing, expired, incorrect and cross-role credentials on both methods. Assert authorized probes return the submitted challenge and the server-configured identity. Run `python -m unittest discover -s tests -v` and confirm the tests fail for the missing receiver.
- [ ] Add `services/control-plane/pyproject.toml` and `services/control-plane/receiver.py`. Implement static methods `validate_workflow(token: str, workflow_json: str)` and `probe_provider(token: str, challenge: str)`. Annotate the return types with concrete plain models. Validate credentials first and traverse the graph using a min-heap of ready identifiers.
- [ ] Rerun the test command. Verify validation errors carry stable codes and authentication errors omit submitted tokens.

## Task 2 — Gateway publication and generated clients

- [ ] Pin a Gateway release, verify its published asset digest and confirm it can host the Python interpreter on this machine. Record OS, architecture and versions in `integrations/graftcode/README.md`.
- [ ] Create `integrations/graftcode/start.ps1` for the receiver module and the verified method allowlist. Bind for local development. Inspect Vision and confirm that the exposed methods and return fields match Task 1.
- [ ] Obtain the npm and PyPI install commands from that instance. Install in `apps/web` and an isolated Python environment respectively. Record package versions and the public contract. Inspect the generated packages before writing caller imports.

## Task 3 — Verify both call paths

- [ ] Create `apps/web/src/App.tsx` and its minimal Vite entry point. Supply a user token at runtime and show the validator result, validation code or invocation failure. In `tests/e2e/workflow.spec.ts`, run the shuffled fork/join, invalid graph, authentication and stopped-Gateway cases against the real receiver.
- [ ] Implement `apps/provider-agent/probe.py` using the generated Python caller. Send a fresh random challenge, verify it and the expected provider ID, and return a failing exit status for rejection or mismatch.
- [ ] Run both clients with each role and with missing and expired tokens. Restart the Gateway, verify current package coordinates and rerun the successful cases. Inspect logs for test credential leakage.
- [ ] Record exact reproducible commands, observed results and unresolved runtime limitations in the integration README. Keep Phase 1 open until both callers pass.

## Preflight evidence

The host reports Windows x64, Python 3.10.11 and Node.js 24.22.1. Gateway was absent from PATH at design review. The Docker client currently cannot find the Docker Desktop Linux engine pipe. Verify the native path first. The official [Gateway releases](https://github.com/grft-dev/graftcode-gateway/releases/tag/v1.5.2) and [Python receiver quick start](https://docs.graftcode.com/quick-start/expose-backend/python) are the installation references.
