import { expect, test, type Page } from "@playwright/test";

const evidence = (p: Page) => p.getByRole("region", { name: "Evidence and citations" });
const earlier = (p: Page) => p.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });

test("Hayden's earlier Philippine appointment is not his last civilian employer or immediate affiliation", async ({ page }) => {
  await page.goto("people/5dd07840-484a-5a8d-be2c-4b1b16545ed6/");
  await expect(earlier(page)).toContainText("Vice Governor and Secretary of Public Instruction");
  await expect(evidence(page)).toContainText("Nomination of Joseph Ralston Hayden as Vice Governor");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).toContainText("University of Michigan");
  for (const name of ["Immediate pre-OSS affiliation", "Last civilian employer before service"]) {
    await expect(page.getByRole("region", { name })).not.toContainText("Government of the Philippine Islands");
  }
});

test("Bigelow's 1943 OSS roster entry is contextual and does not replace earlier banking work", async ({ page }) => {
  await page.goto("people/908d7341-0aa9-5d97-bf4b-b8106beb481a/");
  await expect(earlier(page)).toContainText("State Street Trust Company");
  await expect(evidence(page)).toContainText("Official Register of the United States, 1943");
  await expect(evidence(page)).toContainText("Assistant in the OSS Office of the Director");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("State Street Trust Company");
});

test("Olsen's dated treasury employment remains separate from OSS service", async ({ page }) => {
  await page.goto("people/e2c38b76-bbff-5e9b-a08a-0fc3377188bb/");
  await expect(evidence(page)).toContainText("Special Assistant in May 1943");
  await expect(evidence(page)).toContainText("Official Register of the United States, 1943");
});

test("Morris's register namesake is not published as his employer", async ({ page }) => {
  await page.goto("people/714fdb95-6b2b-5e13-a6e5-901d7340790f/");
  await expect(page.getByRole("heading", { level: 1 })).toContainText("John P Morris");
  await expect(page.getByRole("main")).not.toContainText("War Training Service");
});
