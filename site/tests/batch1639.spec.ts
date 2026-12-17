import { expect, test } from "@playwright/test";

const immediate = (page: import("@playwright/test").Page) =>
  page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
const civilian = (page: import("@playwright/test").Page) =>
  page.getByRole("region", { name: "Last civilian employer before service" });
const earlier = (page: import("@playwright/test").Page) =>
  page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
const evidence = (page: import("@playwright/test").Page) =>
  page.getByRole("region", { name: "Evidence and citations" });

test("Warren's college and yearbook activity do not become an employer", async ({ page }) => {
  await page.goto("people/c13d0727-a63f-52e1-89f1-d573971dfa58/");
  await expect(earlier(page)).toContainText("Wellesley College");
  await expect(earlier(page)).toContainText("Undergraduate student, class of 1943");
  await expect(civilian(page)).not.toContainText("Wellesley College");
  await expect(immediate(page)).not.toContainText("circulation assistant");
  await expect(evidence(page)).toContainText("Printed p. 122");
});

test("Frantz's grant-funded indexing is a predecessor affiliation, not payroll employment", async ({ page }) => {
  await page.goto("people/eb8033c7-3161-5b98-bf1a-5d836b347867/");
  await expect(immediate(page)).toContainText("Grant-supported indexer for Hesperia");
  await expect(immediate(page)).toContainText(/professional affiliation/i);
  await expect(civilian(page)).not.toContainText("American School of Classical Studies at Athens");
  await expect(earlier(page)).toContainText("Princeton University");
});

test("Faison's naval training assignment and earlier teaching are distinct", async ({ page }) => {
  await page.goto("people/8f01ec1e-7a03-5d7b-8ebd-8144fdfd6d85/");
  await expect(immediate(page)).toContainText("Naval flight-recognition instructor and training officer");
  await expect(civilian(page)).toContainText("Williams College");
  await expect(earlier(page)).toContainText("Yale University");
});

test("the similarly named Indian Field Service superintendent is not assigned to Stewart", async ({ page }) => {
  await page.goto("people/55972627-d528-57a7-970f-fbd22d908154/");
  await expect(immediate(page)).not.toContainText("Indian Field Service");
  await expect(civilian(page)).not.toContainText("Office of Indian Affairs");
});
