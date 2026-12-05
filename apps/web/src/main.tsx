import React from "react";
import { createRoot } from "react-dom/client";
import { GraftConfig, NexusReceiver } from "@graft/pypi-nexus-feasibility_fg99v4";
import App from "./App";
import "./style.css";

GraftConfig.host = "ws://127.0.0.1:18740/ws";

async function validate(token: string, graph: string) {
  const result = await NexusReceiver.validateWorkflow(token, graph);
  return {
    valid: await result.valid,
    order_json: await result.orderJson,
    error_code: await result.errorCode,
  };
}

createRoot(document.getElementById("root")!).render(<App validate={validate} />);
