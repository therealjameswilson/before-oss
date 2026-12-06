import { expect, test } from "@playwright/test";

test("Franz Rosenthal’s Army training is separate from civilian teaching", async ({ page }) => {
  expect((await page.goto("./people/b1d00675-6fde-5c54-8235-a3e0fc9911c8/"))?.ok()).toBeTruthy();
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  const civilian = page.getByRole("region", { name: "Last civilian employer before service" });
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  await expect(immediate.getByRole("link", { name: "Army Specialized Training Program", exact: true })).toBeVisible();
  await expect(immediate).not.toContainText("Hebrew Union College");
  await expect(civilian.getByRole("link", { name: "Hebrew Union College", exact: true })).toBeVisible();
  await expect(earlier.getByRole("link", { name: "Landschulheim Florenz", exact: true })).toBeVisible();
  await expect(earlier.getByRole("link", { name: "Lehranstalt für die Wissenschaft des Judentums", exact: true })).toBeVisible();
  await expect(earlier.getByText("Army cook during basic training", { exact: true })).toBeVisible();
});

test("A conflicting Army date does not displace John Rosenfield's documented student status", async ({ page }) => {
  expect((await page.goto("./people/4a18d10f-9c83-559d-9e13-11517f3029c3/"))?.ok()).toBeTruthy();
  const earlier = page.getByRole("region", { name: "Other documented affiliations and occupations" });
  const conflict = page.getByRole("region", { name: "Evidence conflicts" });
  await expect(earlier.getByRole("link", { name: "University of Texas at Austin", exact: true })).toBeVisible();
  await expect(conflict.getByText(/encoded birth year differs/).first()).toBeVisible();
  await expect(earlier).not.toContainText("1942-10-29");
});

test("The dedicated oil companies directory still works at its direct Pages URL", async ({ page }) => {
  expect((await page.goto("./oil-companies/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: "Oil company work list" })).toBeVisible();
});
