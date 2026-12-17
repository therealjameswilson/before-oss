import { expect, test, type Page } from "@playwright/test";

const immediate = (page: Page) => page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const earlier = (page: Page) => page.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });

test("Appleton's foundation project is distinct from his verified faculty appointments", async ({ page }) => {
  await page.goto("people/2be8dce7-b974-5b11-b996-57dc46527584/");
  await expect(immediate(page)).toContainText("Rockefeller Foundation");
  await expect(earlier(page)).toContainText("University of Illinois");
  await expect(earlier(page)).toContainText("Claremont College");
  await expect(evidence(page)).toContainText("does not establish whether Appleton was on the foundation payroll");
});

test("Armstrong's civilian COI appointment is displayed before, not as, OSS work", async ({ page }) => {
  await page.goto("people/59c80068-e66f-5767-a1d8-b828597e4d55/");
  await expect(immediate(page)).toContainText("Coordinator of Information");
  await expect(immediate(page)).toContainText("Research assistant");
  await expect(immediate(page)).toContainText("Documented civilian government employment");
  await expect(evidence(page)).toContainText("exact individual transfer date is not reported");
});

test("Brown's Howard employment is documented without resolving the end-year dispute", async ({ page }) => {
  await page.goto("people/c16abec8-52fe-5012-a312-e5a942e0c88b/");
  await expect(earlier(page)).toContainText("Howard University");
  await expect(earlier(page)).toContainText("end year disputed");
  await expect(earlier(page)).toContainText("New Jersey College for Women");
  await expect(earlier(page)).toContainText("1939 and 1940 summer sessions only");
  await expect(evidence(page)).toContainText("memorial says it ended in 1943");
  await expect(civilian(page)).not.toContainText("Howard University");
});

test("Berthold's earlier research center remains unnamed", async ({ page }) => {
  await page.goto("people/2ecc6771-a360-5790-bb3f-4a3234511f48/");
  await expect(immediate(page)).toContainText("Associate director and bibliographer");
  await expect(immediate(page)).toContainText("Employer not identified by the source");
  await expect(immediate(page)).not.toContainText("University of Chicago");
});

test("Cesan's relocation work is separate from federal employment analysis and railroad work", async ({ page }) => {
  await page.goto("people/544ebcd1-7914-54e0-89fb-b64e67c62535/");
  await expect(immediate(page)).toContainText("War Relocation Authority");
  await expect(immediate(page)).toContainText("Documented civilian government employment");
  await expect(earlier(page)).toContainText("United States Employment Service");
  await expect(earlier(page)).toContainText("Panama Canal Railroad Company");
});

test("Hillman's Rangoon and Allahabad teaching are shown as separate appointments", async ({ page }) => {
  await page.goto("people/8abecc62-85cf-579c-8570-39fb11f74f88/");
  await expect(immediate(page)).toContainText("Ewing Christian College");
  await expect(earlier(page)).toContainText("Judson College");
  await expect(immediate(page)).not.toContainText("Judson College");
});

test("LeRoy's joint date range does not become an immediate employer result", async ({ page }) => {
  await page.goto("people/ee23eb1a-b228-55d8-89ca-3d7d4a44a436/");
  await expect(earlier(page)).toContainText("Library of Congress");
  await expect(earlier(page)).toContainText("qualified lead");
  await expect(immediate(page)).not.toContainText("Library of Congress");
  await expect(evidence(page)).toContainText("date range applies to the combined entry");
});

test("Lohr's Navy Department clerk-typist role is explicitly civilian", async ({ page }) => {
  await page.goto("people/c8252e9e-0678-51e4-a208-c58329ee42a0/");
  await expect(immediate(page)).toContainText("United States Department of the Navy");
  await expect(immediate(page)).toContainText("Clerk-typist");
  await expect(immediate(page)).toContainText("Documented civilian government employment");
  await expect(evidence(page)).toContainText("not an exact transfer date or naval enlistment");
});
