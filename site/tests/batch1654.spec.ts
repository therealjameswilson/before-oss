import { expect, test, type Page } from "@playwright/test";

const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });
const earlier = (page: Page) => page.getByRole("region", {
  name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/,
});
const immediate = (page: Page) => page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
const lastCivilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });

test("Goiran's named embassy appointment is earlier than his unnamed bank work", async ({ page }) => {
  await page.goto("people/5a21cbf5-5612-528c-8692-c1f34219643c/");
  await expect(earlier(page)).toContainText("Embassy of France");
  await expect(lastCivilian(page)).toContainText("Bank credit analyst (bank unnamed)");
  await expect(lastCivilian(page)).not.toContainText("Embassy of France");
});

test("Nehmer's education and fellowship are distinct from his tutoring", async ({ page }) => {
  await page.goto("people/24a36966-0f89-5bd1-b312-d04c3ea5a710/");
  await expect(earlier(page)).toContainText("Tutor");
  await expect(earlier(page)).toContainText("Fellow");
  await expect(evidence(page)).toContainText("A fellowship is recorded as a separate institutional affiliation");
});

test("Child's Avon teaching is not treated as his last civilian employer", async ({ page }) => {
  await page.goto("people/a9b1ec13-509a-57f2-bb04-d2453d49e908/");
  await expect(earlier(page)).toContainText("Avon Old Farms School");
  await expect(evidence(page)).toContainText("cannot be assigned to Avon Old Farms");
  await expect(lastCivilian(page)).not.toContainText("Avon Old Farms School");
});

test("Joyce's cited transfer preserves both official chronologies", async ({ page }) => {
  await page.goto("people/c028d543-df09-5fe6-8a1e-d8dd33a1135c/");
  await expect(immediate(page)).toContainText("Foreign Service officer");
  await expect(evidence(page)).toContainText("November 1943");
  await expect(evidence(page)).toContainText("August 31");
  await expect(earlier(page)).toContainText("Consul, Havana (additional appointment)");
});

test("Common-name State Department entries do not leak into Army profiles", async ({ page }) => {
  await page.goto("people/53508f11-4b44-5eec-8c74-f486f53efb04/");
  await expect(page.locator("main")).not.toContainText("Federal Public Housing Authority");
  await page.goto("people/56123382-f3e8-5227-9ea3-0ff5469cc535/");
  await expect(page.locator("main")).not.toContainText("Office of Price Administration");
});

test("Lorwin's production agencies and the earlier college appointments stay separate", async ({ page }) => {
  await page.goto("people/a491a18b-e11a-5a18-aed6-08355f4027ee/");
  await expect(earlier(page)).toContainText("Ohio State University");
  await expect(earlier(page)).toContainText("Cornell University");
  await expect(earlier(page)).toContainText("Office of Production Management");
  await expect(earlier(page)).toContainText("War Production Board");
  await expect(evidence(page)).toContainText("January 1, 1936");
});

test("Johnson's named magazine affiliation remains qualified", async ({ page }) => {
  await page.goto("people/f3042a24-6176-5590-b6be-6517746e56db/");
  await expect(earlier(page)).toContainText("Self-employed in mining");
  await expect(earlier(page)).toContainText("Reported magazine correspondent");
  await expect(evidence(page)).toContainText("Staff employment and the precise timing of recruitment remain uncertain");
  await expect(immediate(page)).not.toContainText("TIME magazine");
});
