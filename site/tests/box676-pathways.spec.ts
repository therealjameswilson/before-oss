import { expect, test } from "@playwright/test";

const staged = process.env.BEFORE_OSS_EXPECT_BOX676 === "1";
const immediate = "Immediate pre-OSS affiliation";
const civilian = "Last civilian employer before service";
const other = "Other documented affiliations and occupations";

test("Santina's interview supports training and waiting tables, not a named employer or direct handoff", async ({ page }) => {
  expect((await page.goto("./people/939cc4a6-c933-5cd4-8f56-f1ec2b804993/"))?.ok()).toBeTruthy();
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  test.skip(!staged && !(await earlier.count()), "Box 676 is not in this snapshot.");
  await expect(earlier).toContainText("Infantry basic training");
  await expect(earlier).toContainText("Waiter");
  const evidence = page.getByRole("region", { name: "Evidence and citations" });
  await expect(evidence).toContainText("The index prints F");
  await expect(evidence).toContainText("August 1943");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Infantry basic training");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Waiter");
});

test("Sanko's reserve intake is not activation or a named machine-shop employer", async ({ page }) => {
  expect((await page.goto("./people/f0ef41b8-1f22-5cde-b5c0-1cc5d7b406ac/"))?.ok()).toBeTruthy();
  const observed = page.getByRole("region", { name: other });
  test.skip(!staged && !(await observed.count()), "Box 676 is not in this snapshot.");
  await expect(observed).toContainText("Enlisted Reserve Corps entry");
  await expect(observed).toContainText("Machine-shop and related work");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Enlisted Reserve Corps");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Machine-shop");
});

test("the exact-field Santangelo conflict never assigns the other person's job", async ({ page }) => {
  expect((await page.goto("./people/a485132d-3c69-5174-ab85-380af10dd4f0/"))?.ok()).toBeTruthy();
  const conflict = page.getByRole("region", { name: "Evidence conflicts" });
  test.skip(!staged && !(await conflict.count()), "Box 676 is not in this snapshot.");
  await expect(conflict).toContainText("substantively different name");
  await expect(page.getByRole("region", { name: other })).toHaveCount(0);
});

test("Sangari and Sanzari link as possible variants without sharing an occupation", async ({ page }) => {
  expect((await page.goto("./people/ccda3ab9-f651-5dde-b757-227cca8a4532/"))?.ok()).toBeTruthy();
  const peer = page.getByRole("link", { name: "Alfred N Sanzari", exact: true });
  test.skip(!staged && !(await peer.count()), "Box 676 is not in this snapshot.");
  await expect(peer).toBeVisible();
  await expect(page.locator("main")).not.toContainText(/worked as a sheet-metal worker/i);
  await peer.click();
  await expect(page.getByRole("link", { name: "Alfred N Sangari", exact: true })).toBeVisible();
  await expect(page.getByRole("region", { name: "Evidence and citations" })).toContainText("sheet-metal worker");
});
