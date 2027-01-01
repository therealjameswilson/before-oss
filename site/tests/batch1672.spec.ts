import { expect, test, type Page } from "@playwright/test";

const previous = (page: Page) => page.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });

test("A Princeton degree is not a university appointment", async ({ page }) => {
  const res = await page.goto("people/9b21ebbb-4898-5213-97d9-dd7acebf2335/");
  expect(res?.status()).toBe(200);
  for (const statement of ["Harold W. Glidden earned a Princeton doctorate in 1937 for research on ascension stories in literature and art."]) {
    await expect(evidence(page).getByRole("heading", { name: statement, exact: true })).toHaveCount(1);
    await expect(civilian(page)).not.toContainText(statement);
  }
  await expect(evidence(page).locator('a[href*="ias.edu"]')).not.toHaveCount(0);
  for (const role of ["Doctoral student"]) {
    await expect(previous(page)).toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
  }
});

test("The crew interview refines a single film credit", async ({ page }) => {
  const res = await page.goto("people/29506321-e4ab-59e9-98bf-1402c919ad26/");
  expect(res?.status()).toBe(200);
  for (const statement of ["Ralph Hoge recalled serving as head grip for cinematographer Gregg Toland on Citizen Kane."]) {
    await expect(evidence(page).getByRole("heading", { name: statement, exact: true })).toHaveCount(1);
    await expect(civilian(page)).not.toContainText(statement);
  }
  await expect(evidence(page).locator('a[href*="dga.org"]')).not.toHaveCount(0);
  await expect(previous(page).getByText("Grip, Citizen Kane", {exact:true})).toHaveCount(1);
  await expect(previous(page)).not.toContainText("Head grip");
  await expect(civilian(page)).not.toContainText("Citizen Kane");
});

test("Union leadership, vocational study and a qualified London workplace", async ({ page }) => {
  const res = await page.goto("people/f4a70f4c-aa51-5da8-8794-274a312329b2/");
  expect(res?.status()).toBe(200);
  for (const statement of ["Josef Kappius completed a four-year technical apprenticeship and attended a vocational school for foremen in Bochum.","In early summer 1933, Josef Kappius began leading the Bochum group of the Unabhängige Sozialistische Gewerkschaft.","Josef Kappius worked in London at a vegetarian restaurant run by the Internationaler Sozialistischer Kampfbund."]) {
    await expect(evidence(page).getByRole("heading", { name: statement, exact: true })).toHaveCount(1);
    await expect(civilian(page)).not.toContainText(statement);
  }
  await expect(evidence(page).locator('a[href*="degruyterbrill.com"]')).not.toHaveCount(0);
  for (const role of ["Vocational student following a technical apprenticeship","Leader of the Bochum union group","Work in an ISK vegetarian restaurant in London"]) {
    await expect(previous(page)).toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
  }
  const london = previous(page).locator("article").filter({hasText: "Work in an ISK vegetarian restaurant in London"});
  await expect(london).toHaveCount(1);
  await expect(london).toContainText(/medium · qualified lead/i);
  await expect(london).not.toContainText(/Vega|immediate employer/i);
});

test("The Frankfurt work precedes Manchester and does not identify a firm", async ({ page }) => {
  const res = await page.goto("people/b0ace79b-87fe-5a71-9521-5d08a66166e3/");
  expect(res?.status()).toBe(200);
  for (const statement of ["Walter Strüwe worked underground in Frankfurt with other construction trade unionists before leaving Germany in 1937."]) {
    await expect(evidence(page).getByRole("heading", { name: statement, exact: true })).toHaveCount(1);
    await expect(civilian(page)).not.toContainText(statement);
  }
  await expect(evidence(page).locator('a[href*="cia.gov"]')).not.toHaveCount(0);
  for (const role of ["Underground organizer with construction trade unionists"]) {
    await expect(previous(page)).toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
  }
});

test("The 1911 guest appearance does not imply municipal employment", async ({ page }) => {
  const res = await page.goto("people/784aea2c-073c-503b-840a-0ad092b1d650/");
  expect(res?.status()).toBe(200);
  for (const statement of ["Max Willenz appeared as a guest tenor in Rudolf Nelson’s Miss Dudelsack at the municipal theatre in Pressburg, now Bratislava."]) {
    await expect(evidence(page).getByRole("heading", { name: statement, exact: true })).toHaveCount(1);
    await expect(civilian(page)).not.toContainText(statement);
  }
  await expect(evidence(page).locator('a[href*="operaslovakia.sk"]')).not.toHaveCount(0);
  for (const role of ["Guest operetta tenor in Miss Dudelsack"]) {
    await expect(previous(page)).toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
  }
});
