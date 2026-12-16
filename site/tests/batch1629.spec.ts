import { expect, test } from "@playwright/test";

const deull = "a5ecef68-b8c1-5727-a4c5-0fcb9d233aea";
const formerProfile = "827318f1-fe04-5175-a8f1-9d055c52c5b5";

test("Deull's canonical profile retains both index rows and cites the court decree", async ({ page }) => {
  await page.goto(`people/${deull}/`);
  await expect(page.getByRole("heading", { name: "John B Deull", exact: true })).toBeVisible();
  const indexRows = page.getByRole("region", { name: "How the person appears in the index" });
  await expect(indexRows.getByRole("article")).toHaveCount(2);
  await expect(indexRows.getByRole("article").first()).toContainText("John");
  await expect(indexRows.getByRole("article").last()).toContainText("Sol");
  await expect(page.getByRole("link", { name: "Washington County Circuit Court Equity Docket" }).first()).toHaveAttribute("href", /ce469-000027\.pdf#page=63$/);
  await expect(page.getByRole("region", { name: "Last civilian employer before service" }).getByRole("article")).toHaveCount(0);
  await expect(page.getByRole("region", { name: "Other documented affiliations and occupations" })).toContainText("Toolmaking, die sinking or die setting");
});

test("Sol Deull's original stable link still opens the canonical profile", async ({ page }) => {
  await page.goto(`people/${formerProfile}/`);
  await expect(page).toHaveURL(new RegExp(`/people/${deull}/$`));
  await expect(page.getByRole("heading", { name: "John B Deull", exact: true })).toBeVisible();
});

test("Frances Dearborn's qualified work category does not import a professor namesake's employer", async ({ page }) => {
  await page.goto("people/e3ed20fb-6b40-5139-87b0-281802104daf/");
  await expect(page.getByRole("region", { name: "Other documented affiliations and occupations" })).toContainText("Statistical clerical or compilation work");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" }).getByRole("article")).toHaveCount(0);
});

test("the shared Box 501 Army lead does not consolidate the two indexed filings", async ({ page }) => {
  for (const [id, name] of [["af0435c1-a04e-533d-9289-1ee6cdf53e12", "Ivan W McCray"], ["615d5039-2e2c-50fa-b8d4-9e772f537dc6", "Ivna W McCrary"]]) {
    await page.goto(`people/${id}/`);
    await expect(page.getByRole("heading", { name, exact: true })).toBeVisible();
    await expect(page.getByRole("region", { name: "How the person appears in the index" }).getByRole("article")).toHaveCount(1);
    await expect(page.getByRole("heading", { name: "No publishable pre-OSS affiliation is recorded yet" })).toBeVisible();
  }
});
