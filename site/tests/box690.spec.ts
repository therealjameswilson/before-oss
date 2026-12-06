import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX690 !== "1" && !sources.includes("c6310/c6310.pdf#page=8"),
  "Box 690 evidence is not in this public snapshot");

const immediate = "Immediate pre-OSS affiliation";
const civilian = "Last civilian employer before service";
const earlier = "Earlier pre-OSS affiliations";
const context = "Other documented affiliations and occupations";

test("Helen Schuyler has a dated auxiliary intake but no identified civilian employer", async ({ page }) => {
  expect((await page.goto("./people/f9834b32-435e-5903-baef-a44c1e3cb6c1/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: context })).toContainText("Women's Army Auxiliary Corps intake");
  await expect(page.getByRole("region", { name: context })).toContainText("March 17, 1943");
  await expect(page.getByRole("region", { name: context })).toContainText("except bank cashiers");
  await expect(page.getByRole("region", { name: "How the person appears in the index" })).toContainText("1ST SG");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText(/cashier|Auxiliary Corps/);
});

test("the second Schuster's filling-station category does not transfer to the first filing", async ({ page }) => {
  expect((await page.goto("./people/7ddd8ae8-79e5-5d68-a1f1-95bf571c1cf4/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: context })).toContainText("Attendants, filling stations and parking lots");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("filling stations");
  expect((await page.goto("./people/988e5fc2-a081-5c85-b3ca-d442478ff56e/"))?.ok()).toBeTruthy();
  await expect(page.locator("main")).not.toContainText("Attendants, filling stations and parking lots");
  await expect(page.getByRole("region", { name: "What the evidence currently supports" })).toContainText("returns a different name");
  expect((await page.goto("./oil-companies/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: "Oil company work list" })).not.toContainText("Albert H Schuster");
});

test("Sam Schurr's Rutgers study is distinct from the NBER job and its research publication", async ({ page }) => {
  expect((await page.goto("./people/443575d2-8f57-54ce-a7fe-a7b7a6b23fc2/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: earlier })).toContainText("Rutgers University");
  await expect(page.getByRole("region", { name: immediate })).toContainText("National Bureau of Economic Research");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Rutgers");
  await expect(page.getByRole("link", { name: /The Mining Industries.*Original Front Matter/ }).first()).toBeVisible();
  expect((await page.goto("./oil-companies/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: "Oil company work list" })).not.toContainText("Sam H Schurr");
});

test("the Leopold surname variant and candidate work stay qualified", async ({ page }) => {
  expect((await page.goto("./people/62745da7-0c09-58fa-be20-99a797c8d9aa/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { level: 1, name: "Leopold Schwarsschild" })).toBeVisible();
  await expect(page.locator("main")).toContainText("German-language radio commentary writer (candidate identity)");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText(/Berlin|Anzeiger|Voices/);
});

test("Jerome Schuyler's post-OSS Army card is excluded from pre-OSS timelines", async ({ page }) => {
  expect((await page.goto("./people/acba71d8-90b3-5d58-a17c-e74d5172c7c5/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: "What the evidence currently supports" })).toContainText("after OSS dissolution");
  await expect(page.locator("main")).not.toContainText("Army intake; first posting not established");
});
