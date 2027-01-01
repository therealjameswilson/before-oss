import { expect, test, type Page } from "@playwright/test";

const previous = (page: Page) => page.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });
const profile = "people/923a5ed8-6d70-58d7-8452-cbf3fbd05dc0/";
const conflicts = (page: Page) => page.getByRole("region", {name: "Evidence conflicts"});
const preceding = (page: Page) => page.getByRole("region", {name: "Immediate pre-OSS affiliation"});
const company = "Marin Ferić – Brodovlasnik, Split";

test("A named shipping firm and two commands do not imply an immediate transfer", async ({ page }) => {
  expect((await page.goto(profile))?.status()).toBe(200);
  const firm = previous(page).getByRole("link", {name: company, exact:true});
  await expect(firm).toHaveCount(1);
  await expect(previous(page)).toContainText("Merchant captain of the steamships Jadran and Sveti Duje");
  for (const region of [civilian(page), preceding(page)]) {
    await expect(region).not.toContainText(company);
    await expect(region).not.toContainText("Sveti Duje");
  }
  const credit = evidence(page).getByRole("article").filter({hasText: "Ivo Antunović worked for Marin Ferić’s shipping company in Split. He commanded Jadran before taking command of Sveti Duje in 1938."});
  await expect(credit).toHaveCount(1);
  await expect(credit.locator('a[href*="hrcak.srce.hr"]')).not.toHaveCount(0);
  await expect(credit.getByText(/departure date nor a direct transfer/).first()).toBeAttached();
  await firm.click();
  await expect(page).toHaveURL(/organizations\/[\da-f-]+\/$/);
  await expect(page.locator("h1")).toContainText(company);
  await expect(page.locator('a[href$="/'+profile+'"]').first()).toBeVisible();
});

test("The academy, shipping lines and workers’ chamber are separate earlier records", async ({ page }) => {
  await page.goto(profile);
  for (const statement of ["Ivo Antunović completed his merchant marine studies in Bakar in 1919.","Ivo Antunović served as an officer aboard vessels of Dubrovačka plovidba.","Ivo Antunović served as an officer aboard vessels of Jadranska plovidba.","Ivo Antunović handled maritime affairs for the workers’ chamber in Sušak from 1931 to 1933."]) {
    await expect(evidence(page).getByRole("heading", { name: statement, exact:true })).toHaveCount(1);
  }
  for (const line of ["Dubrovačka plovidba","Jadranska plovidba","Radnička komora u Sušaku","Bakar"]) {
    await expect(previous(page)).toContainText(line);
    await expect(civilian(page)).not.toContainText(line);
  }
});

test("The representative and the disputed journal editorship stay distinct", async ({ page }) => {
  await page.goto(profile);
  await expect(conflicts(page)).toContainText("The Croatian Biographical Lexicon calls Antunović the bulletin’s editor from 1929. Oliver Fijo names Marko Curtini as responsible editor at its 1931 launch.");
  await expect(conflicts(page).locator('a[href*="hazu.hr"]')).not.toHaveCount(0);
  await expect(conflicts(page).locator('a[href*="lzmk.hr"]')).not.toHaveCount(0);
  await expect(previous(page)).not.toContainText("Editorial title disputed; date of appointment unresolved");
  await expect(evidence(page)).not.toContainText("The Croatian Biographical Lexicon calls Antunović the bulletin’s editor from 1929. Oliver Fijo names Marko Curtini as responsible editor at its 1931 launch.");
  await expect(evidence(page)).toContainText("Oliver Fijo identifies Ivo Antunović as the Split captains’ club representative for its maritime bulletin in May 1931.");
  await expect(previous(page).locator("article").filter({hasText:"Representative of the captains’ club for its monthly bulletin"})).toContainText(/qualified lead/i);
  await expect(civilian(page)).not.toContainText("Vjesnik");
});
