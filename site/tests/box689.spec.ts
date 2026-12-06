import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
// The tracked public data moves on release cadence; research snapshots are tested explicitly.
test.skip(process.env.BEFORE_OSS_EXPECT_BOX689 !== "1" && !sources.includes("8593-WINTER-CARNIVAL"),
  "Box 689 evidence is not in this public snapshot");

const immediate = "Immediate pre-OSS affiliation";
const civilian = "Last civilian employer before service";
const earlier = "Earlier pre-OSS affiliations";

test("Budd Schulberg's Wanger and Goldwyn jobs are earlier roles, not last-job choices", async ({ page }) => {
  expect((await page.goto("./people/b7a8a36f-3f0e-54c1-a0ff-23c840498501/"))?.ok()).toBeTruthy();
  const work = page.getByRole("region", { name: earlier });
  await expect(work).toContainText("Junior screenwriter");
  await expect(work).toContainText("Walter Wanger Productions");
  await expect(work).toContainText("Samuel Goldwyn");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText(/Wanger|Goldwyn/);
  await expect(page.getByRole("region", { name: immediate })).toContainText("Naval Reserve");
  await work.getByRole("link", { name: "Walter Wanger Productions, Inc." }).click();
  await expect(page.getByRole("heading", { name: "Walter Wanger Productions, Inc.", level: 1 })).toBeVisible();
});

test("Stuart Schulberg's journalism studies are separate from staff work and service", async ({ page }) => {
  expect((await page.goto("./people/63d92813-94cd-578e-942a-c2bdc37a92d8/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: earlier })).toContainText("Journalism student");
  await expect(page.getByRole("region", { name: civilian })).toContainText("Washington Daily News");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("University of Chicago");
  await expect(page.getByRole("region", { name: immediate })).toContainText("Marine Corps");
});

test("Schukraft's 1939 Fort Hunt posting is not described as an OSS transfer", async ({ page }) => {
  expect((await page.goto("./people/14276c8d-2681-5443-9655-c0c160fc3cda/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: earlier })).toContainText("Fort Hunt");
  await expect(page.getByRole("region", { name: earlier })).toContainText("October 1939");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Fort Hunt");
});

test("the two Curtis C Schultz filings retain their distinct grades and outcomes", async ({ page }) => {
  expect((await page.goto("./people/0222b518-60e4-59b3-b3f5-5aed76819510/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: "How the person appears in the index" })).toContainText("T/4");
  await expect(page.locator("main")).toContainText("Army intake; first posting not established");
  expect((await page.goto("./people/b41af879-a52d-58c4-83e8-9b3cb24dc972/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: "How the person appears in the index" })).toContainText("T/5");
  await expect(page.locator("main")).not.toContainText("Army intake; first posting not established");
  await expect(page.getByRole("region", { name: "What the evidence currently supports" })).toContainText("substantively different");
});

test("Ignac Schultz's archival lead does not name a last employer", async ({ page }) => {
  expect((await page.goto("./people/e87090bc-7fac-5a3b-845b-5fbbd9fc5a85/"))?.ok()).toBeTruthy();
  await expect(page.locator("main")).toContainText("WN#25798");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText(/Chamber of Deputies|American Association/);
});
