import { expect, test, type Page } from "@playwright/test";

const immediate = (p: Page) => p.getByRole("region", { name: "Immediate pre-OSS affiliation" });
const civilian = (p: Page) => p.getByRole("region", { name: "Last civilian employer before service" });
const earlier = (p: Page) => p.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
const evidence = (p: Page) => p.getByRole("region", { name: "Evidence and citations" });

test("Stratton's two volunteer organizations do not replace Robert College", async ({ page }) => {
  await page.goto("people/17cdb2c1-6f4e-5de8-843c-b623c8b630e3/");
  await expect(earlier(page)).toContainText("American Volunteer Ambulance Corps");
  await expect(earlier(page)).toContainText("American Field Service");
  await expect(immediate(page)).toContainText("Robert College");
  await expect(immediate(page)).not.toContainText("Ambulance");
});

test("Coster's consular cover stays in the evidence, not the employer cards", async ({ page }) => {
  await page.goto("people/a46a2163-11cd-53c5-b3cf-71285d5df5a6/");
  await expect(evidence(page)).toContainText("Action in North Africa");
  await expect(evidence(page)).toContainText("title as cover");
  await expect(immediate(page)).not.toContainText("vice consul");
  await expect(civilian(page)).not.toContainText("vice consul");
});

test("Vicovari's design credit does not name the gallery as an employer", async ({ page }) => {
  await page.goto("people/6204dcf0-a6fc-5cc1-b593-1f03b9f21dca/");
  await expect(earlier(page)).toContainText("Interior design (published project credit)");
  await expect(earlier(page)).toContainText("qualified lead");
  await expect(evidence(page)).toContainText("Decorators’ Picture Gallery");
  await expect(civilian(page)).not.toContainText("Picture Gallery");
});

test("only the qualified Powers volunteer finding is public", async ({ page }) => {
  await page.goto("people/1f6e7b2f-9e42-53ef-8836-15a7e298ecc6/");
  await expect(earlier(page)).toContainText("Volunteer ambulance section commander");
  await expect(earlier(page)).toContainText("qualified lead");
  await expect(evidence(page)).not.toContainText("Work in the Coca-Cola business");
  await expect(civilian(page)).not.toContainText(/Coca[- ]Cola/i);
});

test("Hastings's class year is not Harvard employment", async ({ page }) => {
  await page.goto("people/09c4a06c-5b44-5a4d-a153-dd598bacf8f5/");
  await expect(earlier(page)).toContainText("Harvard College student");
  await expect(civilian(page)).not.toContainText("Harvard");
});

test("MGM film-actor biography is not ascribed to the indexed Montgomery", async ({ page }) => {
  await page.goto("people/f41578e0-b0ed-505b-8518-b246b5b5cb79/");
  await expect(evidence(page)).toContainText("the actor born Henry Montgomery Jr.");
  await expect(immediate(page)).not.toContainText("American Field Service");
  await expect(civilian(page)).not.toContainText(/MGM|Metro-Goldwyn-Mayer/);
});

test("Ripley's volunteer entry is qualified, not a verified transfer", async ({ page }) => {
  await page.goto("people/f6e73502-4ee3-53fe-8481-7605997a9153/");
  await expect(earlier(page)).toContainText("American Volunteer Ambulance Corps");
  await expect(earlier(page)).toContainText("qualified lead");
  await expect(immediate(page)).not.toContainText("American Volunteer Ambulance Corps");
});
