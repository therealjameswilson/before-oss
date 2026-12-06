import { expect, test } from "@playwright/test";

test("Ruppel’s press and Treasury roles are separate from his last civilian employer", async ({ page }) => {
  expect((await page.goto("./people/f88b3402-5af2-5fcd-acc3-bc46f5eaeeaa/"))?.ok()).toBeTruthy();
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  const bureau = earlier.getByRole("link", { name: "Federal Bureau of Narcotics", exact: true });
  await expect(bureau).toBeVisible();
  await expect(earlier).toContainText("Deputy Commissioner of Narcotics");
  await expect(earlier.getByRole("link", { name: "Columbia Broadcasting System", exact: true })).toBeVisible();
  await expect(earlier).toContainText("1938-12-28");
  const last = page.getByRole("region", { name: "Last civilian employer before service" });
  await expect(last).toContainText("Crowell-Collier");
  await expect(last).not.toContainText("Federal Bureau of Narcotics");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).toContainText("first lieutenant at announced appointment");
});

test("Rushin’s disputed employer is qualified and does not populate the headline roles", async ({ page }) => {
  expect((await page.goto("./people/ebe9c595-df0a-51d7-920b-e90c527185e3/"))?.ok()).toBeTruthy();
  const conflict = page.getByRole("region", { name: "Evidence conflicts" });
  await expect(conflict).toContainText("Home Life Insurance");
  await expect(conflict).toContainText("The Home Insurance Company");
  const other = page.getByRole("region", { name: "Other documented affiliations and occupations" });
  await expect(other.getByRole("link", { name: "The Home Insurance Company", exact: true })).toBeVisible();
  await expect(other).not.toContainText("Through 1943");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("Insurance Company");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("Insurance Company");
});

test("Rusdal’s November 1942 Army entry does not identify a forestry employer", async ({ page }) => {
  expect((await page.goto("./people/edde92d4-39e8-5b9e-a322-f4cf706158d7/"))?.ok()).toBeTruthy();
  const other = page.getByRole("region", { name: "Other documented affiliations and occupations" });
  await expect(other).toContainText("1942-11-25");
  await expect(other).toContainText(/tree topper/i);
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText(/logging firm/i);
});
