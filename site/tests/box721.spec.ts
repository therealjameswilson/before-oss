import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX721 !== "1" && !sources.includes("nprc-crg-part5-508.pdf#page=40"),
  "Box 721 evidence is not in this public snapshot");

test("Box 721 shows Bradish Smith's academy and commission without inventing his OSS predecessor", async ({ page }) => {
  expect((await page.goto("./people/29161151-4e98-5cb3-948e-1392344bc4de/"))?.ok()).toBeTruthy();
  const main = page.getByRole("main");
  await expect(main).toContainText("Cadet; B.S. recorded in 1941");
  await expect(main).toContainText("Second lieutenant of Infantry; first posting not established");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("Military Academy");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("Second lieutenant of Infantry");
});

test("Box 721 keeps the three Edward R Smith profiles while withholding the padded-card lead", async ({ page }) => {
  for (const id of [
    "b2a55b01-d71a-58d0-b04e-42b607a913ff",
    "4d573095-39d5-5ffc-bb00-8f73fdbe167e",
    "d1c26bb7-9468-546e-9496-cfb2a75d1908",
  ]) {
    expect((await page.goto("./people/" + id + "/"))?.ok()).toBeTruthy();
    await expect(page.getByRole("heading", { name: "Edward R Smith", exact: true })).toBeVisible();
    await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText(/forem[ae]n/i);
    await expect(page.getByText("Foremen, n.e.c.", { exact: true })).toHaveCount(0);
  }
});
