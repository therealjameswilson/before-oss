import { expect, test, type Page } from "@playwright/test";

const evidence = (p: Page) => p.getByRole("region", { name: "Evidence and citations" });

test("Bigelow's banking job is documented earlier work, not an inferred transfer", async ({ page }) => {
  await page.goto("people/908d7341-0aa9-5d97-bf4b-b8106beb481a/");
  const earlier = page.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
  await expect(earlier).toContainText("State Street Trust Company");
  await expect(earlier).toContainText("Vice-president");
  await expect(evidence(page)).toContainText("Trust Investments Committee Named");
  await expect(evidence(page)).toContainText("Official Register of the United States, 1945");
  for (const name of ["Immediate pre-OSS affiliation", "Last civilian employer before service"]) {
    await expect(page.getByRole("region", { name })).not.toContainText("State Street Trust Company");
  }
});

test("the register corroborates Holland's previously documented Library of Congress job", async ({ page }) => {
  await page.goto("people/a9869059-b4c2-5994-bd94-87c396a7d7fe/");
  await expect(evidence(page)).toContainText("Official Register of the United States, 1941");
  await expect(evidence(page)).toContainText("Fine Arts");
});

test("the register corroborates Pratt's previously documented labor board employment", async ({ page }) => {
  await page.goto("people/81176968-c401-5cbd-9938-f4bd5a7b8fab/");
  await expect(evidence(page)).toContainText("Official Register of the United States, 1941");
  await expect(evidence(page)).toContainText("Chief Trial Examiner");
});

test("the judge and parcel post administrator are not attached to namesakes by the register", async ({ page }) => {
  await page.goto("people/c95a4d6c-44b9-5016-8cec-7d0d75452f98/");
  await expect(page.getByRole("main")).not.toContainText("District Judge");
  await page.goto("people/d5d22c95-bed2-549d-ae23-1272bd68f224/");
  await expect(page.getByRole("main")).not.toContainText("Director of Parcel Post");
});
