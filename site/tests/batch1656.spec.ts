import { expect, test, type Page } from "@playwright/test";

const section = (page: Page, name: string | RegExp) => page.getByRole("region", { name });
const immediate = (page: Page) => section(page, "Immediate pre-OSS affiliation");
const civilian = (page: Page) => section(page, "Last civilian employer before service");
const earlier = (page: Page) => section(page, /Earlier pre-OSS affiliations|Other documented affiliations and occupations/);
const evidence = (page: Page) => section(page, "Evidence and citations");

test("Mill: teaching, civilian FCC staff, and qualified Army timing stay separate", async ({ page }) => {
  await page.goto("people/511f9726-782f-5792-acaf-9d2bfcc9a96b/");
  await expect(earlier(page)).toContainText("Teaching fellow");
  await expect(civilian(page)).toContainText("Federal Communications Commission");
  await expect(civilian(page)).toContainText("Documented civilian government employment");
  await expect(immediate(page)).toContainText("qualified lead");
  await expect(immediate(page)).not.toContainText("Federal Communications Commission");
});

test("Stelle's institute employment is not a Rockefeller staff job", async ({ page }) => {
  await page.goto("people/3e1a4718-993d-5aae-856d-eb968cebc1ba/");
  await expect(earlier(page)).toContainText("Harvard-Yenching Institute");
  await expect(earlier(page)).toContainText("Executive secretary in China");
  await expect(earlier(page)).toContainText("Rockefeller Foundation");
  await expect(evidence(page)).toContainText("not a finding of salaried foundation employment");
});

test("Crosby's Beirut job predates unnamed later civilian teaching", async ({ page }) => {
  await page.goto("people/d29d09eb-caf5-56bb-98e3-383f542ee39e/");
  await expect(page.getByRole("heading", { level: 1, name: "Richard Crosby" })).toBeVisible();
  await expect(earlier(page)).toContainText("American University of Beirut");
  await expect(civilian(page)).toContainText("Private high-school instructor");
  await expect(civilian(page)).toContainText("Employer not identified by the source");
  await expect(civilian(page)).not.toContainText("American University of Beirut");
});

test("Peters's Army assignment and Treasury employment answer different questions", async ({ page }) => {
  await page.goto("people/4e7dcdd4-137b-563a-a229-3ee62cc5b5bc/");
  await expect(page.getByRole("heading", { level: 1, name: "Stephen Peters" })).toBeVisible();
  await expect(immediate(page)).toContainText("United States Army");
  await expect(civilian(page)).toContainText("United States Department of the Treasury");
  await expect(civilian(page)).toContainText("Documented civilian government employment");
  await expect(earlier(page)).toContainText("Elbasan");
});

test("Anderson's Smith College employment is distinct from her Smith degree", async ({ page }) => {
  await page.goto("people/2a96a2c2-bd5c-5bc2-bebb-e31e0e9b7acc/");
  await expect(immediate(page)).toContainText("Smith College");
  await expect(immediate(page)).toContainText("Assistant professor");
  await expect(earlier(page)).toContainText("Graduate student in landscape architecture");
  await expect(immediate(page)).not.toContainText("Graduate student in landscape architecture");
});

test("McCoy's degree does not create a Florida employer claim", async ({ page }) => {
  await page.goto("people/4696b43a-af78-58b0-830a-e4bcc9c410e4/");
  await expect(earlier(page)).toContainText("Undergraduate student");
  await expect(civilian(page)).not.toContainText("University of Florida");
  await expect(evidence(page)).toContainText("does not settle the point of departure for service");
});

test("Tucker is not added to the Oil Companies collection on postwar evidence", async ({ page }) => {
  await page.goto("oil-companies/");
  await expect(page.getByRole("link", { name: /Robert W(?:heeler)?\.? Tucker/i })).toHaveCount(0);
});

test("A namesake's career does not publish an employment result for Timm", async ({ page }) => {
  await page.goto("people/f2bd8f15-de2a-5220-9d22-866dfee20e50/");
  await expect(page.getByRole("main")).not.toContainText("Richard Wonser Tims");
  await expect(civilian(page)).not.toContainText("Department of Justice");
});
