import { expect, test } from "@playwright/test";

const immediate = (page: import("@playwright/test").Page) =>
  page.getByRole("region", { name: "Immediate pre-OSS affiliation", exact: true });

test("Blythin's law degree is not employment and GE is earlier work", async ({ page }) => {
  await page.goto("people/c821f35b-b8be-5fe2-a0a7-62a617266314/");
  await expect(page.getByRole("link", { name: "General Electric Company", exact: true }).first()).toBeVisible();
  await expect(page.getByText("Law student; LL.B.", { exact: true }).first()).toBeVisible();
  await expect(immediate(page)).not.toContainText("General Electric");
});

test("Dickinson's direct army transfer is not his civilian engineering work", async ({ page }) => {
  await page.goto("people/68544af4-c5dc-51b5-9ecf-041676fee2d1/");
  await expect(immediate(page)).toContainText("Ordnance Section, United States Army Forces in the Middle East");
  await expect(immediate(page)).not.toContainText("Mechanical engineer");
  await expect(page.getByText("Mechanical engineer", { exact: true }).first()).toBeVisible();
});

test("only the matching Scott filing inherits the earlier Infantry work", async ({ page }) => {
  await page.goto("people/728ad677-3ba8-5ba6-a864-7b299a2f212e/");
  await expect(page.getByText("Combat-intelligence training", { exact: true }).first()).toBeVisible();
  for (const id of ["4233dc13-1d6f-589c-a0e7-e96aef57cf37", "8ea4f830-8745-5dad-9473-ecb426682803"]) {
    await page.goto(`people/${id}/`);
    await expect(page.getByRole("heading", { name: "Edward F Scott", exact: true })).toBeVisible();
    await expect(page.getByText("Combat-intelligence training", { exact: true })).toHaveCount(0);
  }
});

test("Wilson's document still shows the occupation without an identified company", async ({ page }) => {
  await page.goto("people/854bfd25-7269-590f-bcea-1479f933bfb2/");
  await expect(page.getByText("Stenographer and clerk", { exact: true }).first()).toBeVisible();
  await expect(page.getByText("Employer not identified by the source.", { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: /public utility company in Salem/i })).toHaveCount(0);
});
