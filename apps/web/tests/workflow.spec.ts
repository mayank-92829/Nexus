import { expect, test } from "@playwright/test";

const cases = [
  ["ordered fork and join", JSON.stringify({nodes: ["D","B","C","A"], edges: [["A","C"],["A","B"],["C","D"],["B","D"]]}), "Execution order: A → B → C → D"],
  ["cycle", JSON.stringify({nodes: ["A"], edges: [["A","A"]]}), "Validation failed: CYCLE"],
  ["unknown endpoint", JSON.stringify({nodes: ["A"], edges: [["A","B"]]}), "Validation failed: UNKNOWN_NODE"],
  ["malformed JSON", "{", "Validation failed: INVALID_JSON"],
];

for (const [name, graph, message] of cases) {
  test(name, async ({page}) => {
    test.skip(Boolean(process.env.NEXUS_PROOF_STATE));
    const token = process.env.NEXUS_USER_TOKEN;
    if (!token) throw new Error("Missing NEXUS_USER_TOKEN for live test");
    await page.goto("/");
    await page.getByLabel("Development credential").fill(token);
    await page.getByLabel("Workflow JSON").fill(graph);
    await page.getByRole("button", {name: "Validate workflow"}).click();
    await expect(page.locator("output")).toHaveText(message, { timeout: 15000 });
  });
}

for (const credential of ["missing", "incorrect", "provider", "expired", "disconnected"]) {
  test(credential, async ({page}) => {
    const state = process.env.NEXUS_PROOF_STATE || "running";
    test.skip(state === "running" ? ["expired", "disconnected"].includes(credential) : credential !== state);
    const token = credential === "missing" ? "" : credential === "incorrect" ? "incorrect"
      : credential === "provider" ? process.env.NEXUS_PROVIDER_TOKEN : process.env.NEXUS_USER_TOKEN;
    if (token === undefined) throw new Error("Missing test credential");
    await page.goto("/");
    await page.getByLabel("Development credential").fill(token);
    await page.getByRole("button", {name: "Validate workflow"}).click();
    await expect(page.locator("output")).toContainText(
      credential === "disconnected" ? "Invocation failed" : "Credential rejected",
      {timeout: 15000});
  });
}
