import { expect, test, type Page } from "@playwright/test";

const previous = (page: Page) => page.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });
const immediate = (page: Page) => page.getByRole("region", {name: "Immediate pre-OSS affiliation"});

const claims = [
  "In 1931 and 1935, New York courts listed Russell B. Livermore as counsel with the law firm Livermore & Livermore.",
  "Russell Blake Livermore graduated from Dartmouth in 1915.",
  "Harvard Law School lists Raymond L. Brittenham in its Class of 1940 and records his subsequent wartime OSS service.",
  "A November 1941 official order names Pierre Hanneton as a chef d’escadron in the G.A.C., the colonial artillery group in Djibouti.",
  "Paul Leistenschneider left his law practice to answer the French mobilization order in 1939.",
  "The Paris bar’s memorial identifies Paul Leistenschneider as a lawyer of the Colmar bar, but does not date that affiliation."
];

for (const [label,person,items,roles] of [
  [
    "Two appearances, not proof of a salaried position",
    "5e1bb0e5-5f1f-55ab-9ed3-40cd50420a7c",
    [
      0,
      1
    ],
    [
      "Livermore & Livermore",
      "Dartmouth"
    ]
  ],
  [
    "Class year is not employment",
    "a84e7663-1088-5c68-98c5-d06ee36e71fd",
    [
      2
    ],
    [
      "Harvard Law School"
    ]
  ],
  [
    "Order identifies an artillery unit, not an OSS transfer",
    "6853e114-e9f6-582d-b123-d1587e66b6ac",
    [
      3
    ],
    [
      "Chef d’escadron"
    ]
  ],
  [
    "Dated mobilization and undated bar association",
    "01ec7648-e9ea-504c-b769-70dc78522dbc",
    [
      4,
      5
    ],
    [
      "Barreau de Colmar"
    ]
  ]
] as const) {
  test(label, async ({page}) => {
    const route = "people/" + person + "/";
    expect((await page.goto(route))?.status()).toBe(200);
    for (const i of items) {
      const article = evidence(page).getByRole("article").filter({ hasText: claims[i] });
      await expect(article).toHaveCount(1);
      await expect(article.getByRole("link").first()).toBeVisible();
    }
    for (const role of roles) {
      await expect(previous(page)).toContainText(role);
      await expect(civilian(page)).not.toContainText(role);
      await expect(immediate(page)).not.toContainText(role);
    }
    if (items[0] === 0) {
      for (const part of ["leagle.com", "hallapproved.com"]) {
        await expect(evidence(page).locator('a[href*="' + part + '"]').first()).toBeVisible();
      }
      const firm = roles[0];
      await previous(page).getByRole("link", { name: firm, exact: true }).first().click();
      await expect(page.locator("h1")).toHaveText(firm);
      await expect(page.locator('a[href$="/' + route + '"]').first()).toBeVisible();
    }
  });
}
