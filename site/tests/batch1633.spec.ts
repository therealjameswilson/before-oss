import { expect, test } from "@playwright/test";

test("Owen's immediate Marine training, last civilian job, and earlier employment are distinct", async ({ page }) => {
  await page.goto("people/360c2ed3-cb24-5dd2-be8b-3c554a89d3d0/");
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  const last = page.getByRole("region", { name: "Last civilian employer before service" });
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  await expect(immediate).toContainText("Naval Aviation preflight training");
  await expect(immediate).not.toContainText("January 1943");
  await expect(last).toContainText("Special War Policy Unit");
  await expect(last).not.toContainText("Fordham University");
  await expect(earlier).toContainText("Fordham University");
  await expect(earlier).toContainText("Foreign Funds Control");
  await expect(page.getByRole("region", { name: "Evidence and citations" }).locator('a[href*="gpo66817.pdf#page=74"]')).not.toHaveCount(0);
});

test("Craig's verified Yale teaching does not turn Princeton study into an immediate job", async ({ page }) => {
  await page.goto("people/fb9b02f9-9dfb-5965-8514-fa5b73e3b2c9/");
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  await expect(earlier).toContainText("Yale University");
  await expect(earlier).toContainText("History teacher");
  await expect(earlier).toContainText("Graduate student in history");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" }).getByRole("article")).toHaveCount(0);
  await expect(page.getByRole("region", { name: "Last civilian employer before service" }).getByRole("article")).toHaveCount(0);
});

test("Gard's Klamath Falls service is a military assignment, not an employer", async ({ page }) => {
  await page.goto("people/be076c5a-d787-592e-a998-b0e44a2fb445/");
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  const other = page.locator("#earlier-affiliations").locator("..");
  await expect(immediate).toContainText("Klamath Falls");
  await expect(immediate).toContainText(/military assignment/i);
  await expect(other).toContainText("University of Hawaii");
  await expect(other).toContainText("University of Washington");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" }).getByRole("article")).toHaveCount(0);
});

test("both Robert B. Craig filings remain distinct and no REA employer is assigned", async ({ page }) => {
  for (const id of ["424db092-142e-5233-a946-607358c39d04", "be38446c-5707-55f2-a991-0525a1a2dd5e"]) {
    await page.goto(`people/${id}/`);
    await expect(page.getByRole("heading", { level: 1 })).toContainText("Robert B Craig");
    await expect(page).toHaveURL(new RegExp(`/people/${id}/$`));
    await expect(page.locator("main")).not.toContainText("Deputy Administrator");
  }
});
