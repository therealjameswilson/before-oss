import { expect, test, type Page } from "@playwright/test";

const previous = (page: Page) => page.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });
const profile = "people/923a5ed8-6d70-58d7-8452-cbf3fbd05dc0/";
const pastor = "people/df88bc48-b19b-57fc-b2d0-52bb4b0c33ad/";
const veteran = "people/2bf67489-dbaf-53ef-82ba-48f25507cd04/";
const immediate = (page: Page) => page.getByRole("region", {name: "Immediate pre-OSS affiliation"});
const statements = [
  "Francis Hayashi graduated from Stanford University. His obituary identifies electrical engineering as his field.",
  "A later obituary reports that Hayashi was running an electrical shop in San Francisco when he was approached about youth work at a church.",
  "Hayashi directed youth religious work at the Japanese Reformed Church in San Francisco.",
  "Hayashi completed a divinity degree at Central Theological Seminary in Dayton, Ohio, in May 1933.",
  "In March 1934 the Japanese American News identified Francis Hayashi as pastor of the Japanese Methodist church in Fresno.",
  "An Associated Press report identifies Tokie Slocum as a War Manpower Commission employee at the time of his July 1943 congressional testimony."
];

test("San Francisco youth work and a Fresno pastorate are distinct from Hayashi’s education", async ({ page }) => {
  expect((await page.goto(pastor))?.status()).toBe(200);
  for (const statement of statements.slice(0,5)) {
    await expect(evidence(page).getByRole("heading", {name:statement,exact:true})).toHaveCount(1);
  }
  for (const label of ["Central Theological Seminary", "Stanford University", "Japanese Methodist Church (Fresno)", "Japanese Reformed Church", "electrical shop"]) {
    await expect(previous(page)).toContainText(label);
    await expect(civilian(page)).not.toContainText(label);
    await expect(immediate(page)).not.toContainText(label);
  }
  await expect(evidence(page).locator('a[href*="19340317.pdf"]').first()).toBeVisible();
  await expect(evidence(page).locator('a[href*="Mar_06_1987.pdf"]').first()).toBeVisible();
  await expect(evidence(page)).toContainText("owner or an employee");
});

test("A wartime Commission job neither dates a transfer nor identifies the last civilian job", async ({ page }) => {
  expect((await page.goto(veteran))?.status()).toBe(200);
  const item = evidence(page).getByRole("article").filter({hasText:statements[5]});
  await expect(item).toHaveCount(1);
  await expect(item).toContainText("does not prove a transfer");
  await expect(item.locator('a[href*="0052_3.pdf#page=22"]')).toHaveCount(1);
  await expect(item.locator('a[href*="1943-07-01"]')).not.toHaveCount(0);
  const agency = "War Manpower Commission";
  await expect(immediate(page)).not.toContainText(agency);
  await expect(civilian(page)).not.toContainText(agency);
  const link = page.getByRole("link",{name:agency, exact:true}).first();
  await expect(link).toBeVisible();
  await link.click();
  await expect(page.locator("h1")).toContainText(agency);
  await expect(page.locator('a[href$="/'+veteran+'"]').first()).toBeVisible();
});
