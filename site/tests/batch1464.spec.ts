import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(!sources.includes("Box 728 protected-field and bounded literal comparisons"), "Box 728 is not in this snapshot");

test("Box 728 distinguishes DuPont employment, Army advice and the qualified OWI assignment", async ({ page }) => {
  expect((await page.goto("./people/f8909416-1e38-5ace-9212-22f155e451b8/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region",{ name: "Last civilian employer before service" })).toContainText("DuPont");
  await expect(page.getByRole("region",{ name: "Immediate pre-OSS affiliation" })).toContainText("Office of War Information");
  await expect(page.getByRole("main")).toContainText(/Director of national sales surveys/i);
  await expect(page.getByRole("main")).toContainText(/accounts differ/i);
});

test("Box 728 shows the earlier RAF commission but qualifies the OSS sequence", async ({ page }) => {
  expect((await page.goto("./people/d014b325-de84-5e57-9b29-5be897a3f4b8/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Flying officer appointed to a short-service commission");
  await expect(page.getByRole("region",{ name: "Immediate pre-OSS affiliation" })).toContainText(/probable/i);
});

test("Box 728 preserves both Soffner filings without sharing prior occupations", async ({ page }) => {
  expect((await page.goto("./people/09426597-aa08-5f50-8bae-68a0a068d0fb/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Henry C Sutton");
  expect((await page.goto("./people/00262806-355a-5598-bce4-f1b49140ed5b/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Heirich C Soffner");
  await expect(page.getByRole("main")).not.toContainText("Clerks, general office");
});
