import { expect, test } from "@playwright/test";

const lockCohort = process.env.BEFORE_OSS_EXPECT_BOX670 === "1";
const earlier = "Earlier pre-OSS affiliations";
const other = "Other documented affiliations and occupations";
const immediate = "Immediate pre-OSS affiliation";
const last = "Last civilian employer before service";

test("Highland-Bavarian is a qualified lead only on the initialized Ryan filing", async ({ page }) => {
  expect((await page.goto("./people/0705018d-b573-5a2c-9da4-a276b8670757/"))?.ok()).toBeTruthy();
  const affiliations = page.getByRole("region", { name: earlier });
  const company = affiliations.getByRole("link", { name: "Highland-Bavarian Corporation", exact: true });
  test.skip(!lockCohort && !(await company.count()), "Box 670 is not in this snapshot.");
  await expect(company).toBeVisible();
  await expect(affiliations).toContainText("medium");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Highland-Bavarian");
  await expect(page.getByRole("region", { name: last })).not.toContainText("Highland-Bavarian");
  expect((await page.goto("./people/7f0acd75-97e9-5547-8a3e-6b59adb7129c/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("link", { name: "Highland-Bavarian Corporation", exact: true })).toHaveCount(0);
});

test("Ryavec's Columbia studies, reserve entry and Army training are not employment", async ({ page }) => {
  expect((await page.goto("./people/09f0913e-ff37-58a4-b50a-cb14d9d13856/"))?.ok()).toBeTruthy();
  const documented = page.getByRole("region", { name: other });
  const college = documented.getByRole("link", { name: "Columbia University", exact: true });
  test.skip(!lockCohort && !(await college.count()), "Box 670 is not in this snapshot.");
  await expect(college).toBeVisible();
  await expect(documented).toContainText("Student; Class of 1944");
  await expect(documented).toContainText("Reserve entry only");
  await expect(documented).toContainText("Army Specialized Training Program trainee");
  await expect(documented).toContainText("Skilled bakery-product production");
  await expect(page.getByRole("region", { name: last })).not.toContainText(/Columbia|Chicago|bakery/i);
});

test("Rybovich's one-digit lead is not an accepted Army posting or employer", async ({ page }) => {
  expect((await page.goto("./people/20623341-a130-593d-8e2b-07394255dbbe/"))?.ok()).toBeTruthy();
  const conflict = page.getByRole("region", { name: "Evidence conflicts" });
  test.skip(!lockCohort && !(await conflict.getByText(/differs by one digit/).count()), "Box 670 is not in this snapshot.");
  await expect(conflict).toContainText("differs by one digit");
  await expect(page.getByRole("region", { name: last })).not.toContainText(/shipyard|boat/i);
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Army entry");
});
