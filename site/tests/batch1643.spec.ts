import { expect, test, type Page } from "@playwright/test";

const earlier = (page: Page) => page.getByRole("region", {
  name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/,
});
const immediate = (page: Page) => page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });

test("the Pure Oil employment appears in the oil directory but is not marked immediate", async ({ page }) => {
  await page.goto("oil-companies/");
  const chittick = page.getByRole("listitem").filter({ has: page.getByRole("heading", { name: /Martin B\.? Chittick/ }) });
  await expect(chittick.getByRole("link", { name: "The Pure Oil Company" })).toBeVisible();
  await expect(chittick).toContainText("high confidence work claim");
  await chittick.getByRole("link", { name: /Martin B\.? Chittick/ }).click();
  await expect(earlier(page)).toContainText("Employee named in a patent proceeding");
  await expect(immediate(page)).not.toContainText("Pure Oil");
  await expect(civilian(page)).not.toContainText("Pure Oil");
});

test("the Armour job is supported without deciding its conflicting end dates", async ({ page }) => {
  await page.goto("people/bac8222f-9ef3-5981-a1a8-b36529eb55f3/");
  await expect(earlier(page)).toContainText("Executive vice president");
  await expect(page.getByRole("region", { name: "Evidence and citations" })).toContainText("the end date is not resolved");
  await expect(civilian(page)).not.toContainText("Armour and Company");
});

test("Ford's freelance work is distinct from the two magazine affiliations", async ({ page }) => {
  await page.goto("people/cb463c42-75dd-58ee-8222-d192e2b2c684/");
  await expect(earlier(page)).toContainText("Freelance magazine writer and author");
  await expect(earlier(page)).toContainText("Vanity Fair");
  await expect(civilian(page)).not.toContainText("Vanity Fair");
});

test("qualified First Boston work does not display an inferred departure in June 1943", async ({ page }) => {
  await page.goto("people/c6efa644-bcad-5e64-9cdd-6eeeb80982b2/");
  await expect(earlier(page)).toContainText("The First Boston Corporation");
  await expect(civilian(page)).not.toContainText("First Boston");
  await expect(page.getByRole("region", { name: "Evidence and citations" })).toContainText("neither it nor the obituary dates entry");
});
