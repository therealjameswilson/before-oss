import { expect, test, type Page } from "@playwright/test";

const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });
const lastCivilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const earlier = (page: Page) => page.getByRole("region", {
  name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/,
});

test("Hoguet's documented civilian appointment does not resolve the Army–Navy discrepancy", async ({ page }) => {
  await page.goto("people/3827085f-b479-536d-a9ef-eb03edde4d2b/");
  await expect(earlier(page)).toContainText("Junior economic analyst at Buenos Aires");
  await expect(earlier(page)).toContainText("Documented civilian government employment");
  await expect(evidence(page)).toContainText("August 10, 1942");
  await expect(evidence(page)).toContainText("the May 1944 Army record and November 1944 Navy listing are not reconciled", { ignoreCase: true });
  await expect(lastCivilian(page)).not.toContainText("Department of State");
});

test("Fuller's unnamed oil work remains a qualified candidate outside the oil-company collection", async ({ page }) => {
  await page.goto("people/49ae4dba-bdf3-5079-b726-8f17bb4ae53f/");
  await expect(earlier(page)).toContainText("Oil drilling and tool-pusher work");
  await expect(earlier(page)).toContainText("medium");
  await expect(evidence(page)).toContainText("The oil company is not named");
  await page.goto("oil-companies/");
  await expect(page.getByRole("link", { name: "Earl Fuller", exact: true })).toHaveCount(0);
});

test("Strasmich's law practice and Koren's civilian State role have separate evidence", async ({ page }) => {
  await page.goto("people/8a29e7f0-d5a9-592c-bad5-39061fd0a0f1/");
  await expect(earlier(page)).toContainText("Attorney in private practice");
  await expect(evidence(page)).toContainText("contemporaneous office observation, not a founding date");
  await expect(lastCivilian(page)).not.toContainText("Attorney in private practice");
  await page.goto("people/9a1ac8e7-e06a-53b9-9ce7-3ceec58b36ff/");
  await expect(lastCivilian(page)).toContainText("Divisional assistant");
  await expect(earlier(page)).toContainText("Wells College");
  await expect(evidence(page)).toContainText("June 22, 1942");
});
