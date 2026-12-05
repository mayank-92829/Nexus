# Nexus Phase 1 — Graftcode feasibility

## Outcome

A developer can open a small React page, validate a workflow through the Python receiver and inspect the returned result. A separate Python provider process can authenticate to that receiver using the caller package generated for Python. These two checks establish the integration boundary for the later workflow studio and provider daemon.

## Approaches

The public React quick start demonstrates package installation against an existing demo service. It can diagnose client setup but leaves the Nexus receiver and provider direction untested. The proposed approach uses a local Gateway and a small Nexus receiver on Windows. A container-built Gateway is the fallback if the Windows release and installed Python interpreter are incompatible. Verify the selected release's runtime support before installing dependencies.

## Contract

Use standalone Gateway mode for the proof. Publish only the two demonstration method contracts to the Graftcode registry. Record the registry identifier for each run and recheck coordinates after a Gateway restart. A project-backed deployment and stable registry identity can be selected later. See the [project key guide](https://docs.graftcode.com/how-to-guides/use-a-portal-project-key).

Expose two methods through an explicit Gateway allowlist. The proposed names below belong to Nexus. Read the actual generated import names and signatures from Vision and the installed packages.

- Workflow validation takes a short-lived development user credential and a JSON string containing node identifiers and directed edges. Require at least one node. Reject duplicate node identifiers, malformed edges, unknown endpoints and cycles. For a valid graph, return a plain result model with a boolean and a string containing the deterministic topological order as JSON. Choose the lexically smallest ready node at each step. For an invalid graph, return a false result with a stable error code.
- A provider probe takes a development provider credential and a fresh challenge string. Return a plain model containing that challenge and the authenticated provider identifier, taken from server-side configuration. The probe creates no reservation or durable registration.
- Authenticate before processing inputs. Reject missing, expired or incorrect credentials and reject credentials for the other role. Keep credentials out of source, browser bundles, logs and evidence. Accept a temporary user credential at runtime. Keep the publication key on the Gateway host.

## Verification

1. Record OS, architecture, interpreter and Gateway release. Run the receiver with only the two allowed methods. Use the registry coordinates emitted for this instance and pin the generated npm and Python package versions.
2. From React, validate a fork-and-join graph with shuffled node order and assert the result fields and stable order. Submit a cycle, malformed JSON and an unknown endpoint. Assert distinct validation codes and that the UI displays each one.
3. From a separate Python process, submit a fresh challenge. Check its value and provider identity in the returned model. Exercise missing, expired and cross-role credentials on both methods. Verify an unauthorized invocation reaches the caller as an error.
4. Stop the receiver, repeat the browser call and verify a connection failure appears. Restart, repeat the original request and verify recovery. Inspect captured logs for credential leakage.
5. Record the actual commands, generated package metadata, test outcomes and any platform limitations. The phase passes only after both callers invoke the receiver successfully and the negative tests pass.

## Boundaries and dependencies

The proof performs no paid inference and needs no GPU or database. Later phases introduce PostgreSQL, execution and reservations. The compute-exchange engineering PDF is needed to check scheduler design before that phase. The builder may choose development ports, fixture names and test tooling. Record the chosen versions and exact startup commands during implementation.

The workspace was empty at inspection. Python 3.10, Node.js and the Docker CLI were discoverable. The Gateway executable was absent from PATH. Runtime compatibility, generated packages and end-to-end invocation remain unverified.

## Sources

- [Graftcode local Gateway guide](https://docs.graftcode.com/how-to-guides/run-gateway-locally)
- [React generated caller guide](https://docs.graftcode.com/quick-start/connect-frontend-to-backend/react)
- [Graftcode contract and runtime limitations](https://docs.graftcode.com/reference/known-limitations)
- [Invocation authentication](https://docs.graftcode.com/how-to-guides/authenticate-graft-calls)
