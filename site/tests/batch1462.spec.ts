import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(!sources.includes("Bounded Box 726 field and literal comparisons"), "Box 726 is not in this snapshot");

test("Box 726 publishes Berkeley teaching without a direct OSS transfer claim", async ({ page }) => {
  expect((await page.goto("./people/70ffc830-4c39-57aa-9acb-d6b30487a942/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("University of California, Berkeley");
  await expect(page.getByRole("main")).toContainText("Chair of the local arrangements committee");
  await expect(page.getByRole("region",{ name: "Immediate pre-OSS affiliation" })).not.toContainText("Berkeley");
  await expect(page.getByRole("region",{ name: "Last civilian employer before service" })).not.toContainText("Berkeley");
});

test("Box 726 qualifies the timing of Jane Smith-Hutton's talk and Smyser's Penn State degree", async ({ page }) => {
  expect((await page.goto("./people/a5740231-e0d5-5cb4-a5a6-549184194458/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Guest speaker at a civic meeting");
  await expect(page.getByRole("main")).toContainText("1943-04-05");
  await expect(page.getByRole("region",{ name: "Last civilian employer before service" })).not.toContainText("League of Women Voters");
  expect((await page.goto("./people/de95bdf0-f67e-5e8c-9216-481a3b5e322f/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("1944 graduate");
  await expect(page.getByRole("main")).toContainText("Enlisted Reserve Corps entry");
});

test("Box 726 withholds a conflicted Army occupation and excludes a 1946 entry from pre-OSS roles", async ({ page }) => {
  expect((await page.goto("./people/588469b6-d7eb-51ba-97fe-739fa48a9e66/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region",{ name: "Evidence conflicts" })).toContainText("Two Army cards");
  await expect(page.getByRole("main")).not.toContainText("Farm hands, general farms");
  expect((await page.goto("./people/3dbc5bde-2890-5e97-89d1-6ce225b533bf/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("1946-01-18");
  await expect(page.getByRole("main")).not.toContainText("Army intake; first posting");
});
