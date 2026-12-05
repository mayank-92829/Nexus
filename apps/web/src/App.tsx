import React, { useState, type FormEvent } from "react";

export interface ValidationResult {
  valid: boolean;
  order_json: string;
  error_code: string;
}

interface Props {
  validate: (token: string, graph: string) => Promise<ValidationResult>;
}

const example = JSON.stringify({
  nodes: ["write", "research", "review"],
  edges: [["research", "write"], ["write", "review"]],
}, null, 2);

export default function App({ validate }: Props) {
  const [graph, setGraph] = useState(example);
  const [token, setToken] = useState("");
  const [status, setStatus] = useState("");
  const [pending, setPending] = useState(false);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setPending(true);
    setStatus("Validating workflow…");
    try {
      const result = await validate(token, graph);
      setStatus(result.valid
        ? "Execution order: " + JSON.parse(result.order_json).join(" → ")
        : "Validation failed: " + result.error_code);
    } catch (error) {
      setStatus(String(error).includes("Unauthorized")
        ? "Credential rejected."
        : "Invocation failed. Check the Gateway connection.");
    } finally {
      setPending(false);
    }
  }

  return <main>
    <h1>Nexus workflow validator</h1>
    <form onSubmit={submit}>
      <fieldset disabled={pending}>
        <label>Development credential <input type="password" autoComplete="off"
          value={token} onChange={event => setToken(event.target.value)} /></label>
        <label>Workflow JSON <textarea rows={16} value={graph}
          onChange={event => setGraph(event.target.value)} /></label>
        <button type="submit">Validate workflow</button>
      </fieldset>
    </form>
    <output aria-live="polite">{status}</output>
  </main>;
}
