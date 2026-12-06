import { expect, test } from "@playwright/test";

test("Rudlin’s London affiliations document occupations without guessing the employers", async ({ page }) => {
  expect((await page.goto("./people/8cfe28a5-65eb-5d9e-9f62-8e2bb4833730/"))?.ok()).toBeTruthy();
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX665 !== "1" && !(await earlier.count()), "Box 665 is not in this snapshot.");
  await expect(earlier.getByRole("link", { name: "London School of Economics", exact: true })).toBeVisible();
  await expect(earlier).toContainText("Research assistant to the Indian delegation");
  await expect(earlier.getByText("Employer not identified by the source.", { exact: true })).toHaveCount(3);
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("London School of Economics");
});

test("Ruddock’s Mutual coverage is dated without inventing a WRNL departure", async ({ page }) => {
  expect((await page.goto("./people/8e36672c-1b9c-5a21-94bd-1a16cf83bca8/"))?.ok()).toBeTruthy();
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  const schedule = earlier.getByText("Announced December 22, 1941; still scheduled June 1942; payroll dates unknown", { exact: true });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX665 !== "1" && !(await schedule.count()), "Box 665 is not in this snapshot.");
  await expect(schedule).toBeVisible();
  await expect(earlier.getByRole("link", { name: "WRNL", exact: true })).toBeVisible();
  await expect(earlier).not.toContainText("Through 1941-12");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("Mutual Broadcasting System");
});

test("The John Rudd and John Rodd filings stay separate and reciprocally linked", async ({ page }) => {
  expect((await page.goto("./people/e1f7be59-d39e-5af8-bf32-cb614968f3dd/"))?.ok()).toBeTruthy();
  const peers = page.getByRole("list", { name: "Related indexed records" });
  const conflict = page.getByRole("region", { name: "Evidence conflicts" });
  const updated = conflict.getByText(/comparison-only form misses/).first();
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX665 !== "1" && !(await updated.count()), "Box 665 is not in this snapshot.");
  await expect(updated).toBeVisible();
  await peers.getByRole("link", { name: "John B Rodd" }).click();
  await expect(page).toHaveURL(/5745b23b-62fe-5556-954f-4c0ea8c8a4c1/);
  await expect(peers.getByRole("link", { name: "John B Rudd" })).toBeVisible();
});
