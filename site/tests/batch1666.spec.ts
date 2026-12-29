import { expect, test, type Page } from "@playwright/test";

const previous = (page: Page) => page.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });

test("Deinum: a studio job, not a university payroll or proven last job", async ({page}) => {
  await page.goto("people/2ad8789d-952b-5baa-a739-331d3324a1d9/");
  await expect(previous(page)).toContainText("Production clerk and second assistant director");
  await expect(previous(page)).toContainText("University of Southern California");
  await expect(previous(page)).toContainText("professional affiliation");
  await expect(civilian(page)).not.toContainText("Fox");
  await expect(evidence(page)).toContainText("fall 1943");
  await expect(evidence(page)).not.toContainText("no employer is established");
  await expect(evidence(page).locator('a[href*="pdxscholar.library.pdx.edu/"]')).not.toHaveCount(0);
});

test("Crisp: the directing contract is distinct from the 1941 acting credit", async ({page}) => {
  await page.goto("people/0fc7ce09-3a9a-5c0b-bcb6-320baef5a15d/");
  await expect(previous(page)).toContainText("Famous Players-Lasky");
  await expect(previous(page)).toContainText("Contract film director");
  await expect(civilian(page)).not.toContainText("Famous Players");
  await expect(evidence(page)).toContainText("The Princess of New York");
  await expect(evidence(page)).toContainText("How Green Was My Valley");
  await expect(evidence(page)).not.toContainText("no specific studio is treated as his employer");
});

test("Kanin: earlier work and acting school leave RKO and Army sequence intact", async ({page}) => {
  await page.goto("people/03835a06-93bb-5db7-846a-aec5e47b58df/");
  for (const earlier of ["Stock clerk","American Academy of Dramatic Arts","George Abbott","Samuel Goldwyn"]) {
    await expect(previous(page)).toContainText(earlier);
    await expect(civilian(page)).not.toContainText(earlier);
  }
  await expect(civilian(page)).toContainText("RKO");
  await expect(page.getByRole("region",{name:"Immediate pre-OSS affiliation"})).toContainText("Army");
});

test("Aswell: the syndication credit is not a civilian employer", async ({page}) => {
  await page.goto("people/70b03b39-e056-5bf4-a522-d4e37bc27f94/");
  await expect(previous(page)).toContainText("Central Press");
  await expect(previous(page)).toContainText("professional affiliation");
  await expect(evidence(page)).toContainText("September 28, 1932");
  await expect(civilian(page)).not.toContainText("Central Press");
});

test("Simonson: the guest lecture is not a university appointment", async ({page}) => {
  await page.goto("people/26043056-c09d-57e7-b939-317010499744/");
  await expect(previous(page)).toContainText("Washington Square Players");
  await expect(previous(page)).toContainText("New York University");
  await expect(civilian(page)).not.toContainText("New York University");
});

test("The printed Bane filing and qualified education both remain visible", async ({page}) => {
  await page.goto("people/abb37bec-7398-528b-a2a1-5db68469c5eb/");
  await expect(page.getByRole("heading",{level:1})).toContainText("Cahrles A Bane");
  await expect(previous(page)).toContainText("University of Chicago");
  await expect(previous(page)).toContainText("medium · qualified lead");
  await expect(civilian(page)).not.toContainText("University of Chicago");
});
