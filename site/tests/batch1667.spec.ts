import { expect, test, type Page } from "@playwright/test";

const previous = (page: Page) => page.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });

test("Covarrubias: preserve the ministry's period name and leave the last job open", async ({page}) => {
  await page.goto("people/41269d6e-aba4-59e4-9899-311d6e7a1800/");
  await expect(previous(page)).toContainText("Secretaría de Comunicaciones y Obras Públicas");
  await expect(previous(page)).toContainText("Map draftsman");
  await expect(civilian(page)).not.toContainText("Secretaría");
  await expect(evidence(page)).toContainText("fourteen");
  await expect(evidence(page)).toContainText("fifteen");
  await expect(evidence(page).locator('a[href*="jornada.com.mx/"]')).not.toHaveCount(0);
  await expect(evidence(page).locator('a[href*="unam.mx/"]')).not.toHaveCount(0);
});

test("Blue: project responsibilities attach to one existing position", async ({page}) => {
  await page.goto("people/eb1d4741-75de-5156-b225-22ec77497f62/");
  await expect(previous(page).getByRole("heading", { name: /Assistant to the director of a community study/ })).toHaveCount(1);
  await expect(previous(page).getByText(/Assistant to the director of a community study/)).toHaveCount(1);
  await expect(previous(page)).toContainText("Peking University");
  await expect(evidence(page)).toContainText("helped tabulate");
  await expect(evidence(page)).toContainText("1938 San Francisco");
  for (const school of ["Sorbonne","Collège de France","Peking University"]) {
    await expect(previous(page)).toContainText(school);
    await expect(civilian(page)).not.toContainText(school);
  }
});

test("Hauge: the court duty and guiding job are not a last employer", async ({page}) => {
  await page.goto("people/4ed0ceb7-943e-597d-8262-08a002733359/");
  await expect(previous(page)).toContainText("dommerfullmektig");
  await expect(previous(page)).toContainText("Summer tour guide");
  await expect(previous(page)).toContainText("1938");
  await expect(civilian(page)).not.toContainText("Deputy judge");
  await expect(civilian(page)).not.toContainText("Oslo");
});

test("Crosby: two different assignments are still one Agora fellowship", async ({page}) => {
  await page.goto("people/835fb815-dfe9-5873-a484-258feb224c72/");
  await expect(evidence(page)).toContainText("Section Ξ (Xi)");
  await expect(evidence(page)).toContainText("Section BB");
  await expect(previous(page).getByRole("heading",{name:"American School of Classical Studies at Athens"})).toHaveCount(1);
  await expect(previous(page)).toContainText("Yale University");
  await expect(civilian(page)).not.toContainText("Yale University");
});

test("Frame and Simonson: student affiliations are not employer findings", async ({page}) => {
  for (const [id,school] of [["1fcd2e74-bf55-56f8-bf4c-e52d1717b629","Mount Holyoke College"],["26043056-c09d-57e7-b939-317010499744","Harvard University"]]) {
    await page.goto("people/"+id+"/");
    await expect(previous(page)).toContainText(school);
    await expect(civilian(page)).not.toContainText(school);
  }
});

test("A legal-bills index and a playing roster cannot create a civilian employer", async ({page}) => {
  for (const [id,unverified] of [["c1e004f0-a1bb-5b4a-ad5a-83fbb0e6c883","United Automobile Workers"],["778fc7f9-6da2-5e73-8988-7d7505d1fbe1","Goodyear"]]) {
    await page.goto("people/"+id+"/");
    await expect(page.getByRole("heading",{level:1})).toBeVisible();
    await expect(civilian(page)).not.toContainText(unverified);
  }
});
