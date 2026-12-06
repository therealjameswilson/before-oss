import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX692 !== "1" && !sources.includes("tesi33178836.pdf"),
  "Box 692 evidence is not in this public snapshot");

const context = "Other documented affiliations and occupations";
const indexed = "How the person appears in the index";

test("Patrick Scoleri's Army intake is separated from his later wartime roster entry", async ({ page }) => {
  expect((await page.goto("./people/f85cd6e5-e667-5cb9-9fee-8c062162afbe/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: context })).toContainText("1943-03-02");
  await expect(page.getByRole("region", { name: "Evidence and citations" })).toContainText("not his initial appointment");
  await expect(page.locator('a[href*="tesi33178836.pdf"]').first()).toBeVisible();
});

test("George H Scott has an occupational group, not verified oil-company employment", async ({ page }) => {
  expect((await page.goto("./people/627d61f1-f7a9-576b-a554-34d7ad3e83da/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: context })).toContainText("Attendants, filling stations and parking lots");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("filling stations");
  expect((await page.goto("./oil-companies/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: "Oil company work list" })).not.toContainText("George H Scott");
});

test("the British note stays on Herbert and not Gordon", async ({ page }) => {
  expect((await page.goto("./people/3d3bc9ba-20a1-5221-a729-4ec74aadd886/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: indexed })).toContainText("British Ci");
  expect((await page.goto("./people/7d142c98-a8b5-5d21-bfec-2deac9fffec8/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: indexed })).not.toContainText("British Ci");
});
