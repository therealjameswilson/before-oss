import { expect, test, type Page } from "@playwright/test";

const cited = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });
const earlier = (page: Page) => page.getByRole("region", {
  name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/,
});
const lastCivilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });

test("Wheeler’s dated instructor appointment is earlier employment, not the last civilian job", async ({ page }) => {
  await page.goto("people/c5d47c44-9d28-5eb4-a610-e325f5858a0e/");
  await expect(earlier(page)).toContainText("Instructor in government");
  await expect(earlier(page)).toContainText("Yale University");
  await expect(cited(page)).toContainText("1938–39");
  await expect(cited(page)).toContainText("Congressional Record, House, March 31, 1954");
  await expect(lastCivilian(page)).not.toContainText("Yale University");
});

test("Hudson’s earlier Selection Trust work does not invent the subsidiary or a direct transfer", async ({ page }) => {
  await page.goto("people/646539a8-4980-57ff-a041-098235dad3e0/");
  await expect(earlier(page)).toContainText("Selection Trust Group");
  await expect(earlier(page)).toContainText("Mining engineer");
  await expect(cited(page)).toContainText("Exact subsidiary, tenure, and transfer to any OSS assignment are not established");
  await expect(lastCivilian(page)).not.toContainText("Selection Trust Group");
});

test("Patterson’s Algiers evidence and Toda’s project work remain qualified", async ({ page }) => {
  await page.goto("people/952afbad-9eec-5ce2-b900-7573ef7cdc17/");
  await expect(cited(page)).toContainText("His match to the indexed OSS filing remains qualified");
  await expect(lastCivilian(page)).not.toContainText("Division of Monetary Research");
  await page.goto("people/8becc7a0-8fd1-51c8-8810-1d90799619ce/");
  await expect(cited(page)).toContainText("editorial assistant on the Weber project");
  await expect(lastCivilian(page)).not.toContainText("Weber project");
});
