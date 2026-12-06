import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(!sources.includes("Bounded Box 724 comparisons"), "Box 724 is not in this snapshot");

test("Box 724 documents Nicol Smith's lecture without calling the college his employer", async ({ page }) => {
  expect((await page.goto("./people/45f220f1-4668-5395-b0e4-f7a4921b254f/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Guest lecturer on the Burma Road");
  await expect(page.getByRole("main")).toContainText("1941-03-12");
  await expect(page.getByRole("main")).toContainText("Burma Road Lecture Best");
  await expect(page.getByRole("main")).not.toContainText("Self-employed");
  await expect(page.getByRole("region",{ name: "Last civilian employer before service" })).not.toContainText("High Point College");
});

test("Box 724 keeps Martin E and Robert B namesakes' categories separate", async ({ page }) => {
  expect((await page.goto("./people/728e98e8-9e89-5db9-854d-57f936580d61/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Machine shop and related occupations");
  expect((await page.goto("./people/d5e5f1d7-0414-5332-bd37-9b07801f9499/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).not.toContainText("Machine shop and related occupations");
  expect((await page.goto("./people/0949e62d-df9f-5a21-bb88-65c0013c8cb8/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Student");
  await expect(page.getByRole("main")).not.toContainText("Salesmen, insurance");
  expect((await page.goto("./people/b11baf40-7e25-5fd2-81a2-ea737792e016/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Salesmen, insurance");
});

test("Box 724 leaves the unknown date and archival disposition unresolved", async ({ page }) => {
  expect((await page.goto("./people/ffae0086-139e-5d29-bf24-85031c780bc6/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("intake date malformed");
  await expect(page.getByRole("main")).not.toContainText("1993");
  expect((await page.goto("./people/669b6669-3b42-5b74-b301-9907128ca8df/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("File sent");
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("R J Smith");
});
