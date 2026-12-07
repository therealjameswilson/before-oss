import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(!sources.includes("Box 730 protected-field and bounded literal comparisons"), "Box 730 is not in this snapshot");

test("Box 730 shows Soulier's dated earlier Spahi assignment and later BCRA posting", async ({ page }) => {
  expect((await page.goto("./people/5e2ddd60-32e7-59d0-852e-e40a7417e178/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("1941-03-14");
  await expect(page.getByRole("region", {name:"Immediate pre-OSS affiliation"})).toContainText("BCRA in London");
  await expect(page.getByRole("region", {name:"Last civilian employer before service"})).not.toContainText("Spahi");
});

test("Box 730 uses the historical museum name for Soustelle's 1937 appointment", async ({ page }) => {
  expect((await page.goto("./people/827e491a-a547-522d-9b9a-51c3f6fe01db/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText(/ethnographie du Trocadéro/);
  await expect(page.getByRole("main")).toContainText(/Musée de l.Homme/);
  await expect(page.getByRole("main")).toContainText("1937");
  await expect(page.getByRole("region", {name:"Immediate pre-OSS affiliation"})).not.toContainText("Trocadéro");
});

test("Box 730 does not convert Southworth's OSS application into an appointment", async ({ page }) => {
  expect((await page.goto("./people/58145339-5a55-546f-8488-e6e8d7e38a3b/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Texas Technological College");
  await expect(page.getByRole("main")).toContainText("application was not accepted");
  await expect(page.getByRole("region", {name:"Immediate pre-OSS affiliation"})).not.toContainText("Office of War Information");
  await expect(page.getByRole("region", {name:"Last civilian employer before service"})).not.toContainText("Spanish Information Bureau");
});

test("Box 730 retains Sorrels's identity without projecting a 1946 card before OSS", async ({ page }) => {
  expect((await page.goto("./people/0241cc2f-f4cb-547c-86a3-f133a64fa472/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("November 1946");
  await expect(page.getByRole("region", {name:"Immediate pre-OSS affiliation"})).not.toContainText("1946");
});
