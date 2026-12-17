import { expect, test, type Page } from "@playwright/test";

const immediate = (page: Page) => page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
const earlier = (page: Page) => page.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });

test("Olson's Library and War Department positions are both civilian and not an asserted immediate transfer", async ({ page }) => {
  await page.goto("people/3abac725-5dc7-57c7-a171-7ccc8941f0a6/");
  await expect(earlier(page)).toContainText("Library of Congress");
  await expect(earlier(page)).toContainText("United States War Department");
  await expect(earlier(page)).toContainText("Documented civilian government employment");
  await expect(immediate(page)).not.toContainText("United States War Department");
});

test("Reams's Federal Security Agency appointment is shown separately from COI and War", async ({ page }) => {
  await page.goto("people/43b7dfc1-ec29-5f9d-9a19-f462dc332880/");
  await expect(immediate(page)).toContainText("Federal Security Agency");
  await expect(immediate(page)).toContainText("Documented civilian government employment");
  await expect(immediate(page)).not.toContainText("Farm Security Administration");
  await expect(earlier(page)).toContainText("Coordinator of Information");
});

test("Robinson's undated Mount Holyoke appointment remains qualified", async ({ page }) => {
  await page.goto("people/4a3b1be1-1a1a-5fe0-a6b5-720585b4c1d5/");
  await expect(earlier(page)).toContainText("Mount Holyoke College");
  await expect(earlier(page)).toContainText("appointment date not established");
  await expect(earlier(page)).toContainText("qualified lead");
  await expect(immediate(page)).not.toContainText("Mount Holyoke College");
});

test("Smith's Foreign Economic Administration role follows Justice and NYU", async ({ page }) => {
  await page.goto("people/a4964eb0-1eae-55d2-824d-35e486de2049/");
  await expect(immediate(page)).toContainText("Foreign Economic Administration");
  await expect(immediate(page)).toContainText("Documented civilian government employment");
  await expect(earlier(page)).toContainText("United States Department of Justice");
  await expect(earlier(page)).toContainText("New York University");
});

test("Staples's Princeton role is documented without naming an unproven March 1942 agency", async ({ page }) => {
  await page.goto("people/0f7aa741-130b-5311-832d-58695c62ac71/");
  await expect(earlier(page)).toContainText("Princeton University");
  await expect(evidence(page)).toContainText("begins before the June OSS establishment");
  await expect(immediate(page)).not.toContainText("Office of Censorship");
});

test("Tuchscher's newspaper is unnamed but her federal staff job is named", async ({ page }) => {
  await page.goto("people/7a7cc39d-f5f6-5acd-bac5-0a09bacd19e1/");
  await expect(immediate(page)).toContainText("United States Civil Service Commission");
  await expect(earlier(page)).toContainText("Reporter and editor");
  await expect(earlier(page)).toContainText("Employer not identified by the source");
});

test("Wilson's unnamed utility does not enter the oil-company collection", async ({ page }) => {
  await page.goto("people/9baee23c-1450-55b7-a879-16860a69be4b/");
  await expect(immediate(page)).toContainText("Clerk, public utility");
  await expect(immediate(page)).toContainText("Employer not identified by the source");
  await page.goto("oil-companies/");
  await expect(page.getByRole("link", { name: /Ellen (C\.?|Claire) Wilson/i })).toHaveCount(0);
});

test("Burgeson's Radcliffe degree is shown as study and not immediate employment", async ({ page }) => {
  await page.goto("people/dec47eda-1f66-5004-af89-d32b0a23909d/");
  await expect(earlier(page)).toContainText("Radcliffe College");
  await expect(earlier(page)).toContainText("Graduate student");
  await expect(earlier(page)).toContainText("degree year only");
  await expect(immediate(page)).not.toContainText("Radcliffe College");
});

test("Brown's existing memorial citation attributes its signed author without losing the date dispute", async ({ page }) => {
  await page.goto("people/c16abec8-52fe-5012-a312-e5a942e0c88b/");
  await expect(evidence(page)).toContainText("Daniel F. McCall");
  await expect(earlier(page)).toContainText("end year disputed");
});
