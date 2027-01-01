import { expect, test, type Page } from "@playwright/test";

const previous = (page: Page) => page.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });
const immediate = (page: Page) => page.getByRole("region", {name: "Immediate pre-OSS affiliation"});
const editor="0f55541a-2613-5de1-99f7-4ca1d1888598";
const trades=["a8f0b92a-a130-5abb-8479-431ce6d9166b","9a1c90a5-1814-5512-ab42-215aee2c207d","039e7b8a-c80f-5fc6-afd4-3c6babeb2336","f23de7b7-1bcd-5eb3-a422-a0b5eb513a10","34e58922-9d9c-5f44-8c5e-537a605900d7","2b34c859-063a-59e1-83f4-3d11a3ef16fb"];
const duties=[
  "Library staff member",
  "Research librarian",
  "Staff member responsible for library research",
  "Founding editor",
  "Series editor, Jews and the Post-War World"
];
const references=[
  "https://www.encyclopedia.com/religion/encyclopedias-almanacs-transcripts-and-maps/duker-abraham-gordon",
  "https://www.encyclopedia.com/religion/encyclopedias-almanacs-transcripts-and-maps/duker-abraham-gordon",
  "https://www.jta.org/archive/jewish-information-library-opened-to-public",
  "https://www.digifind-it.com/westfield/data/newspapers/Westfield%20Leader/1969/1969-03-06.pdf#page=3",
  "https://www.jta.org/archive/pamphlet-on-jewish-emancipation-published-by-american-jewish-committees-institute"
];
const statements=[
  "Encyclopaedia Judaica places Abraham Gordon Duker on the library staff of the Jewish Theological Seminary from 1927 to 1933.",
  "A biographical account identifies Abraham Gordon Duker as research librarian at the Graduate School of Jewish Social Work from 1934 to 1938.",
  "Abraham G. Duker worked on the American Jewish Committee staff. In March 1940 he was responsible for research at its Library of Jewish Information.",
  "Abraham Duker was the founding editor of Contemporary Jewish Record. Encyclopaedia Judaica dates his editorial work there to 1938–41.",
  "Two wartime notices identify Abraham G. Duker as editor of the American Jewish Committee’s series Jews and the Post-War World."
];

test("Staff work, library jobs, magazine and series credits retain their own evidence", async({page})=>{
  expect((await page.goto("people/"+editor+"/"))?.status()).toBe(200);
  for (const [i, sentence] of statements.entries()) {
    const entry=evidence(page).getByRole("article").filter({hasText:sentence});
    await expect(entry).toHaveCount(1);
    await expect(entry.locator('a[href="'+references[i]+'"]').first()).toBeVisible();
    await expect(entry).toContainText(i<2?"medium":"high");
    await expect(previous(page)).toContainText(duties[i]);
    await expect(immediate(page)).not.toContainText(duties[i]);
    await expect(civilian(page)).not.toContainText(duties[i]);
  }
  const committee="American Jewish Committee";
  await expect(previous(page)).toContainText("1934");
  await expect(previous(page)).toContainText("1940");
  await expect(evidence(page)).toContainText("1944");
  await expect(immediate(page)).not.toContainText(committee);
  await expect(civilian(page)).not.toContainText(committee);
  await previous(page).getByRole("link",{name:committee,exact:true}).first().click();
  await expect(page.locator("h1")).toHaveText(committee);
  await expect(page.locator('a[href$="/people/'+editor+'/"]').first()).toBeVisible();
});

test("Six industry classifications do not admit an employer to the oil directory",async({page})=>{
  expect((await page.goto("oil-companies/"))?.status()).toBe(200);
  await expect(page.locator(".oil-directory__person")).toHaveCount(22);
  for(const id of trades){
    await expect(page.locator('a[href$="/people/'+id+'/"]')).toHaveCount(0);
    expect((await page.goto("people/"+id+"/"))?.status()).toBe(200);
    await expect(evidence(page)).toContainText(/petroleum|refining/i);
  }
});
