import { expect, test } from "@playwright/test";

test("Rovzar’s reported service and disputed 1941 date are shown separately", async ({ page }) => {
  expect((await page.goto("./people/6a0b270a-ba6d-5253-b9f9-3c4d253fea3e/"))?.ok()).toBeTruthy();
  const conflict = page.getByRole("region", { name: "Evidence conflicts" });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX663 !== "1" && !(await conflict.count()), "Box 663 is not in this snapshot.");
  await expect(conflict).toContainText("until August 1942");
  const other = page.getByRole("region", { name: "Other documented affiliations and occupations" });
  await expect(other).toContainText("Reported wartime service; exact dates disputed");
  await expect(other).not.toContainText("From 1941-01");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("82nd Airborne");
});

test("Rousseau’s schools do not appear as civilian employers", async ({ page }) => {
  expect((await page.goto("./people/29b45c50-ab50-572e-b6a5-5de049261dd9/"))?.ok()).toBeTruthy();
  const eton = page.getByRole("link", { name: "Eton College", exact: true });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX663 !== "1" && !(await eton.count()), "Box 663 is not in this snapshot.");
  await expect(eton).toBeVisible();
  await expect(page.getByRole("link", { name: "Sorbonne", exact: true })).toBeVisible();
  const last = page.getByRole("region", { name: "Last civilian employer before service" });
  await expect(last).toContainText("National Gallery of Art");
  await expect(last).not.toContainText(/Eton|Sorbonne|Harvard/);
});

test("Rounds’s London assignment is distinct from Oran and not an immediate transfer", async ({ page }) => {
  expect((await page.goto("./people/d2089639-305b-53c1-bc42-30329693d98e/"))?.ok()).toBeTruthy();
  const london = page.getByText("Consultant in London", { exact: true });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX663 !== "1" && !(await london.count()), "Box 663 is not in this snapshot.");
  const other = page.getByRole("region", { name: "Other documented affiliations and occupations" });
  await expect(london).toBeVisible();
  await expect(other).toContainText("Oran");
  await expect(other).toContainText("Volunteer flyer");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("Allied Force Headquarters");
});
