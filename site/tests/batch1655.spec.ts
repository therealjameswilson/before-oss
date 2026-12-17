import { expect, test, type Page } from "@playwright/test";

const earlier = (page: Page) => page.getByRole("region", {
  name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/,
});
const immediate = (page: Page) => page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });

test("Wright's principal and lecturer jobs are distinct from his graduate study", async ({ page }) => {
  await page.goto("people/2ec84e9a-5e64-5dc9-8227-cb806101b381/");
  await expect(earlier(page)).toContainText("Principal, Presbyterian mission high schools");
  await expect(earlier(page)).toContainText("Lecturer in history");
  await expect(immediate(page)).toContainText("doctoral student");
  await expect(immediate(page)).not.toContainText("Lecturer in history");
  await expect(evidence(page)).toContainText("Tabriz, Rasht and Hamadan");
});

test("Brodie's state tax work and NYU instruction are cited staff roles", async ({ page }) => {
  await page.goto("people/10bf4e6e-9e55-51ba-99bf-3b9411b25c1a/");
  await expect(earlier(page)).toContainText("New York State Tax Commission");
  await expect(earlier(page)).toContainText("Economics instructor");
  await expect(earlier(page)).toContainText("Documented civilian government employment");
});

test("Kaylor's named gas utility is not an oil company", async ({ page }) => {
  await page.goto("people/33776bd6-1b42-5016-8bf1-af1848c7c728/");
  await expect(civilian(page)).toContainText("Washington Gas Light Company");
  await expect(evidence(page)).toContainText("does not date a particular purchasing title");
  await page.goto("oil-companies/");
  await expect(page.getByRole("link", { name: /James S Kaylor/ })).toHaveCount(0);
});

test("Tibbetts's immediate Bryn Mawr affiliation is student status", async ({ page }) => {
  await page.goto("people/134dccdb-07cf-53ba-8a6a-5cedb980acee/");
  await expect(immediate(page)).toContainText("Bryn Mawr College");
  await expect(immediate(page)).toContainText("Graduate student in history");
  await expect(civilian(page)).not.toContainText("Bryn Mawr College");
});

test("Block's institution uses the documented 1944 name", async ({ page }) => {
  await page.goto("people/d18776c2-d7f7-5deb-8978-c83415f72ee7/");
  await expect(earlier(page)).toContainText("Army Industrial College");
  await expect(evidence(page)).toContainText("renaming to 1946");
  await expect(civilian(page)).not.toContainText("Army Industrial College");
});

test("The unrelated Barrett biographies do not become public employer claims", async ({ page }) => {
  await page.goto("people/091f8be1-7746-54be-80ba-2045524ffbcb/");
  await expect(page.locator("main")).not.toContainText("Office of the Coordinator of Inter-American Affairs");
  await expect(page.locator("main")).not.toContainText("National University of Mexico");
});

test("Beyer published teaching does not resolve the uncertain Lawrence campus", async ({ page }) => {
  await page.goto("people/9348f926-6bde-5a30-ac2f-d7e269ccd6de/");
  await expect(earlier(page)).toContainText("Morningside College");
  await expect(evidence(page)).toContainText("not a faculty roster");
  await expect(civilian(page)).not.toContainText("Lawrence University");
});

test("Magistretti's employer and military assignment remain separate", async ({ page }) => {
  await page.goto("people/6abf47e5-2b1e-52a6-9b9b-32e37670fc40/");
  await expect(civilian(page)).toContainText("Department of the Navy");
  await expect(earlier(page)).toContainText("Army service before or during OSS assignment");
  await expect(immediate(page)).not.toContainText("Army service before or during OSS assignment");
});
