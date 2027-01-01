import { expect, test, type Page } from "@playwright/test";

const previous = (page: Page) => page.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });
const immediate = (page: Page) => page.getByRole("region", {name: "Immediate pre-OSS affiliation"});
const [chretien, bazin, gelissen] = ["86acb7be-f510-57a5-92a2-8dd2556fd316","96d4a880-8ca9-5611-bc1a-7546e4c01e10","052f0cf8-a7c8-5200-b7e1-34f05f2569cc"];
const roles = [
  "Intercolonial intelligence post, Dakar",
  "Intelligence and counterintelligence duties, Algeria",
  "Naval service including the fleet depot at Cherbourg",
  "Seafarer aboard the SS Rijn",
  "Press department posting",
  "Dutch intelligence assignment and loan to OSS"
];
const facts = [
  "André Mazel places Jean Chrétien at an intercolonial intelligence post in Dakar that he left in 1940.",
  "Jean Chrétien was posted to French intelligence in Algeria in late 1940. He directed North African counterintelligence from Algiers.",
  "Paulina Brault dates Pierre Paul Bazin’s French Navy assignment to September 6, 1939, and reports service at the fleet depot in Cherbourg.",
  "Gerard Gelissen signed on aboard the SS Rijn for a voyage to Finland and sailed from Delfzijl on August 2, 1943.",
  "Gerard B. Gelissen was posted to the press department of the Dutch legation in Sweden in October 1943.",
  "The Dutch Bureau Inlichtingen in London lent Gerard B. Gelissen to the OSS Secret Intelligence Branch for training as a parachute agent."
];
const primaryLinks = [
  "https://www.asso-minerve.fr/documentation/dossier/cahiers-du-cdec/cahiers-cesat-042-decembre-2015.pdf#page=61",
  "https://www.asso-minerve.fr/documentation/dossier/cahiers-du-cdec/cahiers-cesat-042-decembre-2015.pdf#page=61",
  "https://www.museedelaresistanceenligne.org/media.php?expo=&media=9238",
  "https://www.museumengelandvaarders.nl/blog/bubi-gelissen",
  "https://www.museumengelandvaarders.nl/blog/bubi-gelissen",
  "https://www.museumengelandvaarders.nl/blog/bubi-gelissen"
];

async function profile(page: Page, id: string, factsToCheck: number[]) {
  expect((await page.goto("people/"+id+"/"))?.status()).toBe(200);
  for (const i of factsToCheck) {
    const claim = evidence(page).getByRole("article").filter({ hasText: facts[i] });
    await expect(claim).toHaveCount(1);
    await expect(claim.locator('a[href="'+primaryLinks[i]+'"]').first()).toBeVisible();
    await expect(claim).toContainText(i===0 || i===2 ? "medium":"high");
    const region = i===5 ? immediate(page) : previous(page);
    await expect(region).toContainText(roles[i]);
    await expect(civilian(page)).not.toContainText(roles[i]);
    if(i!==5) await expect(immediate(page)).not.toContainText(roles[i]);
  }
}

test("Dakar is qualified; Algiers is a French posting, not a transfer", async ({page})=>{
  await profile(page, chretien, [0,1]);
  await expect(previous(page)).toContainText("1940");
  await expect(evidence(page)).toContainText("André Mazel");
});

test("The navy date is not a commissioning date or a named locksmith employer", async ({page})=>{
  await profile(page, bazin, [2]);
  await expect(previous(page)).toContainText("French Navy");
  await expect(previous(page)).toContainText("1939");
  await expect(evidence(page)).toContainText("locksmith");
  await expect(civilian(page)).not.toContainText("French Navy");
});

test("The Dutch bureau lent the agent to OSS; the earlier ship and press office remain separate", async ({page})=>{
  await profile(page, gelissen, [3,4,5]);
  await expect(immediate(page)).toContainText("Bureau Inlichtingen");
  await expect(immediate(page)).not.toContainText("SS Rijn");
  await expect(previous(page)).toContainText("October 1943");
  await expect(civilian(page)).not.toContainText("Bureau Inlichtingen");
  const link = previous(page).getByRole("link", { name: "Netherlands Legation in Stockholm", exact:true }).first();
  await link.click();
  await expect(page.locator("h1")).toHaveText("Netherlands Legation in Stockholm");
  await expect(page.locator('a[href$="/people/'+gelissen+'/"]').first()).toBeVisible();
});
