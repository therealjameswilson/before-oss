import { expect, test, type Page } from "@playwright/test";

const previous = (page: Page) => page.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });
const immediate = (page: Page) => page.getByRole("region", {name: "Immediate pre-OSS affiliation"});
const data = [
  [
    "3b2e307c-2e90-50fc-aa80-a0203028cef8",
    [
      "The Collinsville News listed Cal Tinney as editor of Oologah Oozings in its April 23 and October 15, 1936 issues."
    ]
  ],
  [
    "8c7c3eb2-5ce0-5166-80ac-7048616e1961",
    [
      "The Putney School lists a Hans Hollstein teaching German, Latin and horsemanship in 1937–40. The match to this filing is probable, not certain."
    ]
  ],
  [
    "1585a5b0-ac2f-5d96-b31c-73de8d94b1ca",
    [
      "Paul Makanowitzky studied violin with Ivan Galamian in Paris before his wartime service.",
      "Paul Makanowitzky gave a violin recital at the Salle Gaveau in Paris in 1929 and made his New York debut in 1937."
    ]
  ]
] as const;

for (const [pid, observations] of data) {
  test("Prewar credit versus employment: " + pid, async ({page}) => {
    const route = "people/" + pid + "/";
    expect((await page.goto(route))?.status()).toBe(200);
    for (const claim of observations) {
      const cited = evidence(page).getByRole("article").filter({hasText:claim});
      await expect(cited).toHaveCount(1);
      await expect(cited.getByRole("link").first()).toBeVisible();
    }
    const name = pid === data[0][0] ? "Oologah Oozings" :
      pid === data[1][0] ? "The Putney School" : "Salle Gaveau";
    await expect(civilian(page)).not.toContainText(name);
    await expect(immediate(page)).not.toContainText(name);
    await expect(previous(page)).toContainText(name);
    if (pid === data[1][0]) {
      await expect(page.getByText("medium · qualified lead",{exact:true}).first()).toBeVisible();
      await expect(evidence(page)).toContainText("1937–40");
      await expect(evidence(page).locator('a[href*="putneyschool.org"]').first()).toBeVisible();
    } else if (pid === data[0][0]) {
      await expect(evidence(page)).toContainText("Both mastheads");
      await expect(evidence(page).locator('a[href*="gateway.okhistory.org"]')).toHaveCount(3);
      await expect(evidence(page)).toContainText("1943");
    } else {
      await expect(evidence(page)).toContainText("1929");
      await expect(evidence(page)).toContainText("1937");
      await expect(evidence(page)).toContainText("1942");
      await previous(page).getByRole("link",{name,exact:true}).first().click();
      await expect(page.locator("h1")).toHaveText(name);
      await expect(page.locator('a[href$="/'+route+'"]').first()).toBeVisible();
    }
  });
}
