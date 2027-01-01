import { expect, test } from "@playwright/test";

const badge = "Documented civilian government employment";

test("Campisi's FBI employment is documented without claiming a direct transfer", async ({ page }) => {
  await page.goto("people/c0de9136-ec25-504d-8726-a2da730273a5/");
  const last = page.getByRole("region", { name: "Last civilian employer before service", exact: true });
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation", exact: true });
  await expect(last).toContainText("Federal Bureau of Investigation");
  await expect(last.getByRole("link", { name: badge, exact: true })).toBeVisible();
  await expect(last).toContainText(/military leave/i);
  await expect(immediate).not.toContainText("Federal Bureau of Investigation");
});

test("Downes's teaching is indexed under the period school name", async ({ page }) => {
  await page.goto("people/f443009b-dd5f-542b-9a0c-3af2d21f8611/");
  await expect(page.getByRole("link", { name: "Roxbury School (Cheshire, Connecticut)", exact: true }).first()).toBeVisible();
  await expect(page.getByText("Name in source: Cheshire Academy")).toBeVisible();
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation", exact: true })).not.toContainText("Roxbury");
});

test("the Salant filings remain separate and the price agency timing is qualified", async ({ page }) => {
  await page.goto("people/93c704f1-d779-574e-abb8-6e1e43d7892f/");
  await expect(page.getByRole("link", { name: "Attorney General's Committee on Administrative Procedure", exact: true }).first()).toBeVisible();
  await page.goto("people/6c8ab049-4cc4-5f79-8a77-feb65859c5e4/");
  await expect(page.getByText(/dates of appointment|named offices|dated individual appointment/).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "Attorney General's Committee on Administrative Procedure", exact: true })).toHaveCount(0);
});
