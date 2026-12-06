import { expect, test } from "@playwright/test";

const staged = process.env.BEFORE_OSS_EXPECT_BOX671 === "1";
const earlier = "Earlier pre-OSS affiliations";
const immediate = "Immediate pre-OSS affiliation";
const civilian = "Last civilian employer before service";

test("Sachs's oil-company client is not counted as an oil-company employer", async ({ page }) => {
  expect((await page.goto("./people/58471566-2651-592b-aee3-ef84d6c84925/"))?.ok()).toBeTruthy();
  const other = page.getByRole("region", { name: earlier });
  const cities = other.getByRole("link", { name: "Cities Service Oil Company", exact: true });
  test.skip(!staged && !(await cities.count()), "Box 671 is not in this snapshot.");
  await expect(cities).toBeVisible();
  await expect(other).toContainText("Independent economic study for the company");
  await expect(other).toContainText("spans documented OSS service");
  await expect(other).toContainText("Director of Economics and Investment Research; later vice president");
  const predecessor = page.getByRole("region", { name: immediate });
  await expect(predecessor).toContainText("March 22, 1944");
  await expect(predecessor).not.toContainText("Cities Service");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Cities Service");
  expect((await page.goto("./oil-companies/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("link", { name: "Alexander Sachs", exact: true })).toHaveCount(0);
});

test("Saarinen's partnership, earlier work and disputed dates remain separate", async ({ page }) => {
  expect((await page.goto("./people/e5310f4d-4d3a-5ecb-88e0-6347d7d3d112/"))?.ok()).toBeTruthy();
  const other = page.getByRole("region", { name: earlier });
  const office = other.getByRole("link", { name: "Office of Norman Bel Geddes", exact: true });
  test.skip(!staged && !(await office.count()), "Box 671 is not in this snapshot.");
  await expect(office).toBeVisible();
  await expect(other).toContainText("Flint Institute of Research and Planning");
  await expect(other).toContainText("Architecture student; BFA in 1934");
  const firm = page.getByRole("region", { name: immediate });
  await expect(firm).toContainText("Saarinen and Swanson");
  await expect(firm).not.toContainText("Through 1942");
  const disagreement = page.getByRole("region", { name: "Evidence conflicts" });
  await expect(disagreement).toContainText("1944");
  await expect(disagreement).toContainText("1945");
});

test("the 1946 Army record does not supply Saul Sacks's earlier occupation", async ({ page }) => {
  expect((await page.goto("./people/04a47d76-0755-515d-b36f-8de50d4743f6/"))?.ok()).toBeTruthy();
  const dateEvidence = page.getByText(/surviving Army entry is dated October 1946/);
  test.skip(!staged && !(await dateEvidence.count()), "Box 671 is not in this snapshot.");
  await expect(dateEvidence.first()).toBeVisible();
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("1946");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("1946");
});
