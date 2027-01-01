import { expect, test, type Page } from "@playwright/test";

const previous = (page: Page) => page.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });
const immediate = (page: Page) => page.getByRole("region", {name: "Immediate pre-OSS affiliation"});

const checks = [
  [
    "13a8b947-166a-56ce-877b-8cad0e236f48",
    "A January 1940 issue of Variety identifies H. B. Allinsmith as general manager of Western Electric Co. of Cuba.",
    "medium",
    "General manager",
    "Western Electric Co. of Cuba",
    "Western Electric Co. of Cuba",
    "b1ec9250-f7e9-55e9-997c-3dbae1edb9f0",
    [
      "https://archive.org/details/variety137-1940-01/page/n2/mode/1up",
      "https://www.worldradiohistory.com/Archive-International-Television-Almanac/1956/International-Television-Almanac-1956-1-Whos-Who.pdf",
      "https://www.cia.gov/readingroom/docs/CIA-RDP13X00001R000100140007-2.pdf",
      "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf",
      "https://www.digifind-it.com/maplewood/data/city-directories/1942/1942_p3.pdf",
      "https://www.archives.gov/research/holocaust/finding-aid/military/rg-226.html"
    ]
  ],
  [
    "a01d3769-07b9-5afe-ac91-dddf76492b0f",
    "The Italian embassy lists for Japan identify Nerio Brunetti as air attaché, with the rank of lieutenant colonel, in 1939 and 1940.",
    "high",
    "Air attaché (lieutenant colonel)",
    "Ambasciata italiana in Giappone",
    "Italian Embassy in Japan",
    "6fa3939a-023a-54f7-b86b-136468a8c51f",
    [
      "https://edizionicafoscari.unive.it/media/pdf/books/978-88-6969-569-8/978-88-6969-569-8-ch-36_0Og89Fl.pdf#page=4",
      "https://edizionicafoscari.unive.it/it/edizioni4/libri/978-88-6969-569-8/",
      "https://www.esteri.it/wp-content/uploads/2024/01/Mancini_RSI_2023.pdf#page=553",
      "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-database.pdf",
      "https://www.archives.gov/research/holocaust/finding-aid/military/rg-226.html"
    ]
  ]
] as const;
const undecided = [
  "66c5ca60-c97e-5a46-9531-8d8ae6ee81b9",
  "7e707cf1-72be-56f4-abad-5fba832aef1c",
  "3d21a554-42bf-5928-add8-71d9d4968073",
  "13ef6972-e78c-5d39-9be6-0321ca2f6c7c",
  "9ece69db-450e-5b69-9284-a25e6e59db10",
  "1abc0ce2-0d69-578d-a5ad-bde9eb3a0558",
  "6e1c800f-7073-58d8-bcbb-1bb9025f81f3",
  "b7cb76c1-7784-53f2-b951-22c3ce8f0d27"
];

test("A printed manager and an air attaché are earlier roles, not transfers", async ({page}) => {
  for (const [id, text, rating, role, asPrinted, canonical, org, links] of checks) {
    expect((await page.goto("people/"+id+"/"))?.status()).toBe(200);
    const entry = evidence(page).getByRole("article").filter({hasText:text});
    await expect(entry).toHaveCount(1);
    await expect(entry).toContainText(rating);
    for (const link of links) await expect(entry.locator('a[href="'+link+'"]').first()).toBeVisible();
    await entry.locator("summary").first().click();
    await expect(entry).toContainText(rating==="medium" ? "start or departure" : "arrival or departure");
    await expect(previous(page)).toContainText(role);
    await expect(previous(page)).toContainText(canonical);
    await expect(immediate(page)).not.toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
    if (rating==="medium") {
      await expect(previous(page)).toContainText(/qualified/i);
      await expect(previous(page)).toContainText("1929");
      await expect(previous(page)).toContainText(asPrinted);
    }
    await previous(page).locator('a[href$="/organizations/'+org+'/"]').first().click();
    await expect(page.locator("h1")).toHaveText(canonical);
    await expect(page.locator('a[href$="/people/'+id+'/"]').first()).toBeVisible();
  }
});

test("Eight other records do not inherit a bank, a company or a military posting", async ({page}) => {
  for (const id of undecided) {
    expect((await page.goto("people/"+id+"/"))?.status()).toBe(200);
    await expect(evidence(page)).toBeVisible();
    for (const [, statement,,, ,org] of checks) {
      await expect(evidence(page)).not.toContainText(statement);
      await expect(civilian(page)).not.toContainText(org);
      await expect(immediate(page)).not.toContainText(org);
    }
  }
});
