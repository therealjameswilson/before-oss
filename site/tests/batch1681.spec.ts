import { expect, test, type Page } from "@playwright/test";

const previous = (page: Page) => page.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });
const immediate = (page: Page) => page.getByRole("region", {name: "Immediate pre-OSS affiliation"});
const findings = [
  [
    "a7986e37-d8f4-526b-be9f-7dc3000e5a6f",
    "In Lisbon, Charles Friediger handled nonreligious contacts for Félix Morlion’s Pro Deo network.",
    "medium",
    "https://www.euskadi.eus/contenidos/informacion/06_urazandi_coleccion/es_712/adjuntos/urazandi28.pdf#page=294"
  ],
  [
    "a7986e37-d8f4-526b-be9f-7dc3000e5a6f",
    "Koldo San Sebastián names Charles Friediger as a co-founder of the American Center Pro Deo in New York alongside Félix Morlion and Anna M. Brady.",
    "high",
    "https://www.euskadi.eus/contenidos/informacion/06_urazandi_coleccion/es_712/adjuntos/urazandi28.pdf#page=294"
  ],
  [
    "a7986e37-d8f4-526b-be9f-7dc3000e5a6f",
    "San Sebastián also credits Charles Friediger with helping start Catholic International Press, the service that issued CIP Correspondence.",
    "medium",
    "https://www.euskadi.eus/contenidos/informacion/06_urazandi_coleccion/es_712/adjuntos/urazandi28.pdf#page=294"
  ],
  [
    "3a256c5c-9667-5809-87cf-c4ef61e0c011",
    "A memorial biography places Tibor K. Keszthelyi in college in the United States between his arrival in 1939 and his Army entry in November 1942.",
    "medium",
    "https://www.uswarmemorials.org/html/people_details.php?PeopleID=34825"
  ],
  [
    "5eb2a538-66e6-58b5-97f4-2b3adef7e32e",
    "Gaspare Nicotri was one of three people who led Palermo’s Comitato delle opposizioni by February 1925.",
    "high",
    "https://www.storiamediterranea.it/wp-content/uploads/mediterranea/p2362/b757.pdf#page=83"
  ]
] as const;
const inconclusive = [
  "13f63cd0-4037-5c70-9b9c-3fef0c5bb16a",
  "0b9b2137-06b0-5602-8f46-2bfd3679dec3",
  "7adba476-c1ff-5e70-be8c-c22627824b82",
  "d629c011-f9b7-5595-bc3b-92f30729c48b",
  "2a8f13b5-b087-5c1e-9d25-ecb956442770",
  "54cc06ea-1ec4-5b1b-b7d7-ca22c2df07d5",
  "c770c23c-76be-549b-a654-430c5d5972ae",
  "c3a24106-9058-57b8-a882-30d1ca27e536",
  "d683d7ac-1ef9-5508-ace1-804a22056419",
  "bf74d86c-94cf-5191-92d5-f60b97c64d37"
];

test("Press organizing, opposition leadership and college attendance keep separate evidence", async ({page}) => {
  let last = "";
  for (const [id, statement, rating, url] of findings) {
    if (last !== id) {
      expect((await page.goto("people/"+id+"/"))?.status()).toBe(200);
      last = id;
    }
    const entry = evidence(page).getByRole("article").filter({hasText:statement});
    await expect(entry).toHaveCount(1);
    await expect(entry).toContainText(rating);
    await expect(entry.locator('a[href="'+url+'"]').first()).toBeVisible();
    await expect(previous(page)).toBeVisible();
    await expect(civilian(page)).not.toContainText(/American Center Pro Deo|Catholic International Press|Comitato delle opposizioni|College attendance/i);
    await expect(immediate(page)).not.toContainText(/American Center Pro Deo|Catholic International Press|Comitato delle opposizioni|College attendance/i);
  }
  await expect(previous(page)).toContainText("1925");
});

test("Unmatched correspondence and later credits do not establish a civilian employer", async ({page}) => {
  for (const id of inconclusive) {
    expect((await page.goto("people/"+id+"/"))?.status()).toBe(200);
    await expect(page.locator("h1")).toBeVisible();
    await expect(civilian(page)).not.toContainText(/Sulzberger|McGraw.Hill|WQQW|Hollywood Quarterly/);
    await expect(evidence(page)).toBeVisible();
  }
});
