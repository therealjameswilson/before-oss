import { expect, test } from "@playwright/test";

const immediate = "Immediate pre-OSS affiliation";
const civilian = "Last civilian employer before service";
const earlier = "Earlier pre-OSS affiliations";
const context = "Other documented affiliations and occupations";

test("Schaffenberger has a verified studio job separate from his Army pathway", async ({ page }) => {
  expect((await page.goto("./people/05f87d2a-63ca-5d99-8e87-8fa6fa78cbd4/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { name: "Kurt P Schaffenberge", level: 1 })).toBeVisible();
  await expect(page.getByRole("region", { name: immediate })).toContainText("Training art and display work");
  await expect(page.getByRole("region", { name: civilian })).toContainText("Binder Studio");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Fawcett");
  await expect(page.getByRole("region", { name: earlier })).toContainText("Summer machine-shop work");
  await expect(page.getByRole("region", { name: earlier })).toContainText("1st Special Service Company");
  await expect(page.getByRole("region", { name: earlier })).toContainText("Pratt Institute");
  await page.getByRole("region", { name: civilian }).getByRole("link", { name: "Binder Studio" }).click();
  await expect(page.getByRole("heading", { level: 1, name: "Binder Studio" })).toBeVisible();
});

test("Schaffner's documented Navy work and college study are not civilian jobs", async ({ page }) => {
  expect((await page.goto("./people/55beaabb-a0c9-5220-8d04-0177e2a1ed6e/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: immediate })).toContainText("probable immediate");
  await expect(page.getByRole("region", { name: earlier })).toContainText("Government and English student");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText(/Navy|Franklin & Marshall|Columbia/);
});

test("Schantz has a dated military posting but it does not transfer to Scantz", async ({ page }) => {
  expect((await page.goto("./people/9aa9b60a-3337-5305-a27d-a4f65cbe3252/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: context })).toContainText("763rd Military Police Battalion");
  await expect(page.getByRole("region", { name: context })).toContainText("Route workers category");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Camp Foster");
  await page.getByRole("list", { name: "Related indexed records" }).getByRole("link", { name: "Raymond B Scantz" }).click();
  await expect(page.getByRole("heading", { name: "Raymond B Scantz", level: 1 })).toBeVisible();
  await expect(page.locator("main")).not.toContainText("Camp Foster");
});

test("the Schaefer note remains in the printed row and namesake careers are not assigned", async ({ page }) => {
  expect((await page.goto("./people/59c707e4-6f88-5e88-9b03-dff8d4150eff/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: "How the person appears in the index" })).toContainText("French");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("French");
  expect((await page.goto("./people/c8443a24-e4c3-57f6-a9e8-15110ff3f22b/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: civilian })).not.toContainText(/FCC|State Department|Columbia/);
  await expect(page.getByRole("region", { name: immediate })).toContainText("No reviewed claim");
});
