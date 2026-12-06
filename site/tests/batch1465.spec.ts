import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(!sources.includes("Box 729 protected-field and bounded literal comparisons"), "Box 729 is not in this snapshot");

test("Box 729 shows Sønsteby's education and dated employment separately", async ({ page }) => {
  expect((await page.goto("./people/cf853711-8d0e-57db-9b23-2b0d101d5211/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("1940-03-26");
  await expect(page.getByRole("main")).toContainText("Machine bookkeeping course");
  await expect(page.getByRole("region", {name:"Immediate pre-OSS affiliation"})).not.toContainText("Gjensidige");
  await expect(page.getByRole("region", {name:"Last civilian employer before service"})).not.toContainText("Maskinbokholderiskolen");
});

test("Box 729 corroborates Songy's wartime identity without naming an employer", async ({ page }) => {
  expect((await page.goto("./people/aa915e34-3cbf-50d1-88dd-fbcdb9f9e524/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("French National Archives finding aid");
  await expect(page.getByRole("region", {name:"Last civilian employer before service"})).not.toContainText("Footman");
});

test("Box 729 qualifies the airborne link and does not turn reserve records into a first posting", async ({ page }) => {
  expect((await page.goto("./people/8c8efd33-2060-5c04-87f5-09599b422571/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", {name:"Immediate pre-OSS affiliation"})).toContainText(/probable/i);
  expect((await page.goto("./people/d6bf9abb-5bef-5887-b188-df9930ef13e3/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Enlisted reserve record; activation not established");
});
