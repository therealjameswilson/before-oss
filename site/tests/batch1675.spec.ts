import { expect, test, type Page } from "@playwright/test";

const previous = (page: Page) => page.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });
const immediate = (page: Page) => page.getByRole("region", {name: "Immediate pre-OSS affiliation"});
const route = "people/ce859bd0-f8c0-5ef0-bf66-1eb19aaa52da/";
const earlier = [
  "Claude Dansey went to Washington with Arthur Balfour’s mission in April 1917 as an officer of MI5’s Branch E.",
  "The War Office listed Major Claude Edward Marjoribanks Dansey on the British General Staff in September 1917.",
  "A 1918 War Office notice identifies Claude Edward Dansey with the Monmouthshire Regiment and gives his brevet rank of lieutenant-colonel."
];
const attachment = "Britain’s June 1943 honours list described Sir Claude Dansey as attached to a department of the Foreign Office.";

test("Three British records before OSS do not establish a transfer or civilian wages",async ({ page }) => {
  expect((await page.goto(route))?.status()).toBe(200);
  for (const claim of earlier) {
    await expect(evidence(page).getByRole("heading",{name:claim,exact:true})).toHaveCount(1);
  }
  for (const value of ["Branch E officer","Major, General Staff","Monmouthshire Regiment"]) {
    await expect(previous(page)).toContainText(value);
    await expect(civilian(page)).not.toContainText(value);
    await expect(immediate(page)).not.toContainText(value);
  }
  for (const citation of ["#page=97","supplement/9863","page/3751"]) {
    await expect(evidence(page).locator('a[href*="'+citation+'"]').first()).toBeVisible();
  }
});

test("The 1943 attachment does not replace the existing intelligence service record",async ({page})=>{
  await page.goto(route);
  const item = evidence(page).getByRole("article").filter({ hasText:attachment });
  await expect(item).toHaveCount(1);
  await expect(item.locator('a[href*="supplement/2421"]')).not.toHaveCount(0);
  await expect(item).toContainText("not the start of a second job");
  await expect(evidence(page)).toContainText("assistant chief");
  const office="Foreign Office (United Kingdom)";
  await expect(civilian(page)).not.toContainText(office);
  await expect(immediate(page)).not.toContainText(office);
  await page.getByRole("link",{name:office,exact:true}).first().click();
  await expect(page.locator("h1")).toHaveText(office);
  await expect(page.locator('a[href$="/'+route+'"]').first()).toBeVisible();
});
