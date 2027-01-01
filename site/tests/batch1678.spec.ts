import { expect, test, type Page } from "@playwright/test";

const previous = (page: Page) => page.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });
const immediate = (page: Page) => page.getByRole("region", {name: "Immediate pre-OSS affiliation"});

const officers = ["51da4744-aece-5630-a1bd-e47bc3356d73","b5c889e5-13d7-5a47-bb1d-f8536f24be22"];
const findings = [
  "Alan Judd places Wilfred Dunderdale with the British Admiralty’s Naval Intelligence Division in Odessa in 1918.",
  "The Royal Naval Volunteer Reserve gave Wilfred A. Dunderdale the temporary honorary rank of sub-lieutenant effective July 3, 1919.",
  "Tim Spicer places Dunderdale’s posting to Constantinople after his formal entry into Britain’s Secret Intelligence Service in 1921.",
  "A service biography places Wilfred Dunderdale in charge of the British intelligence station in Paris from 1926.",
  "The June 11, 1942 honours list identifies Wilfred Albert Dunderdale as an acting commander in the Royal Naval Volunteer Reserve.",
  "A British officer register reports a November 1940 Intelligence Corps commission for Richard Gaunt Arnold-Baker and lists him on the Scottish Command intelligence staff in April 1941."
];
const ranks = [
  "https://spectator.com/article/the-spy-with-the-bullet-proof-rolls-royce/",
  "https://www.thegazette.co.uk/London/issue/31532/page/11002/data.pdf",
  "https://aspectsofhistory.com/wilfred-biffy-dunderdale/",
  "https://aspectsofhistory.com/wilfred-biffy-dunderdale/",
  "https://www.thegazette.co.uk/London/issue/35586/page/2480/data.pdf",
  "https://www.unithistories.com/officers/Army_officers_A07.html"
];

test("The two reserve grades keep the dates and the biographical postings preserve uncertainty", async ({page})=>{
  expect((await page.goto("people/"+officers[0]+"/"))?.status()).toBe(200);
  for (const [i, claim] of findings.slice(0,5).entries()) {
    const item=evidence(page).getByRole("article").filter({hasText:claim});
    await expect(item).toHaveCount(1);
    await expect(item.locator('a[href="'+ranks[i]+'"]').first()).toBeVisible();
    if ([0,2,3].includes(i)) await expect(item).toContainText("medium");
  }
  await expect(previous(page)).toContainText("Temporary honorary sub-lieutenant");
  await expect(previous(page)).toContainText("Acting commander");
  await expect(evidence(page)).toContainText("Foreign Office");
  await expect(evidence(page)).toContainText("Madrid");
  const reserve="Royal Naval Volunteer Reserve (United Kingdom)";
  for (const field of [civilian(page),immediate(page)]) {
    await expect(field).not.toContainText(reserve);
    await expect(field).not.toContainText("Foreign Office");
    await expect(field).not.toContainText("Secret Intelligence Service");
  }
  await previous(page).getByRole("link",{name:reserve,exact:true}).first().click();
  await expect(page.locator("h1")).toHaveText(reserve);
  await expect(page.locator('a[href$="/people/'+officers[0]+'/"]').first()).toBeVisible();
});

test("Scottish Command is qualified; a later decoration does not date the posting",async({page})=>{
  expect((await page.goto("people/"+officers[1]+"/"))?.status()).toBe(200);
  const item=evidence(page).getByRole("article").filter({hasText:findings[5]});
  await expect(item).toHaveCount(1);
  await expect(item).toContainText("medium");
  await expect(item.locator('a[href="'+ranks[5]+'"]').first()).toBeVisible();
  await expect(previous(page)).toContainText("Scottish Command");
  await expect(evidence(page)).toContainText("1948");
  for(const field of [immediate(page),civilian(page)]) {
    await expect(field).not.toContainText("Scottish Command");
  }
});
