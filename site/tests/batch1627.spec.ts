import { expect, test } from "@playwright/test";

test("Allen Dulles has a confirmed file link, an older employer, and the unchanged index spelling", async ({ page }) => {
  await page.goto("people/7fcfdbed-345d-5e4d-8166-edde0efc8ffb/");
  await expect(page.getByRole("heading", { name: "Allen W Dullles", exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "NAID 2171692" })).toHaveAttribute("href", "https://catalog.archives.gov/id/2171692");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).toContainText("Sullivan & Cromwell");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).toContainText("Coordinator of Information");
  await expect(page.getByRole("region", { name: "Earlier pre-OSS affiliations" })).toContainText("Ewing Christian College");
  await expect(page.getByText("Available digital material may be a selected extract, not the complete jacket.")).toBeVisible();
  await expect(page.getByText(/unconfirmed search alias/)).toHaveCount(0);
});

test("Argyropais's graduate study is dated without claiming a direct OSS transition", async ({ page }) => {
  await page.goto("people/a21b2937-f993-5cb1-91e4-a7d85eef14ee/");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("Clark University");
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  await expect(earlier).toContainText("Clark University");
  await expect(earlier).toContainText("Graduate student in geography");
});

test("the Clover Dulles candidate is not assigned either namesake's employer", async ({ page }) => {
  await page.goto("people/99dd2090-ca2d-5631-af58-fb8e41b34768/");
  await expect(page.getByRole("heading", { name: "No publishable pre-OSS affiliation is recorded yet" })).toBeVisible();
  await expect(page.getByRole("region", { name: "Last civilian employer before service" }).getByRole("article")).toHaveCount(0);
});
