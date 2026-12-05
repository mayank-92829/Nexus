import { expect, test } from "@playwright/test";
import { access, writeFile } from "node:fs/promises";
import { join } from "node:path";

test("one open page recovers after the Gateway restarts", async ({page}) => {
  const dir = process.env.NEXUS_RECOVERY_DIR;
  test.skip(!dir, "The lifecycle verifier controls the Gateway for this test");
  test.setTimeout(300000);
  const waitForSignal = async (name: string) => {
    await expect.poll(() => access(join(dir!, name)).then(() => true, () => false),
      {timeout: 240000}).toBeTruthy();
  };
  await page.goto("/");
  await page.getByLabel("Development credential").fill(process.env.NEXUS_USER_TOKEN!);
  const submit = page.getByRole("button", {name: "Validate workflow"});
  const status = page.locator("output");
  const order = "Execution order: research → write → review";
  await submit.click();
  await expect(status).toHaveText(order);
  await writeFile(join(dir!, "connected"), "");
  await waitForSignal("stopped");
  await submit.click();
  await expect(status).toContainText("Invocation failed", {timeout: 20000});
  await writeFile(join(dir!, "disconnected"), "");
  await waitForSignal("restarted");
  await submit.click();
  await expect(status).toHaveText(order, {timeout: 20000});
});
