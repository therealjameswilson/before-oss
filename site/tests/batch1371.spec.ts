import { expect, test } from "@playwright/test";

const routes = {
  reboa: "./people/f591b9c2-b6cb-5305-8125-4d54615467c4/",
  reddick: "./people/b4fdc79a-27eb-5457-9125-3435e6a31f0d/",
  read: "./people/d1b224f9-97fc-5bc8-8aac-088a4f139d48/",
  redacted: "./people/6a846dd9-b29a-5b8d-b4de-b54d826ff669/",
};

test("Batch 1371 publishes index, attempt and evidence coverage separately", async ({ request }) => {
  const response = await request.get("./data/stats.json");
  expect(response.ok()).toBeTruthy();
  expect(await response.json()).toMatchObject({
    source_rows: 23_978,
    person_entities: 23_932,
    research_attempted_people: 23_932,
    source_inspected_people: 23_932,
    archival_review_assessed_people: 23_932,
    verified_employer_people: 807,
    verified_affiliation_people: 2_108,
    published_claims: 16_039,
  });
});

test("Reboa's recruitment status and earlier civilian work have separate labels", async ({ page }) => {
  const response = await page.goto(routes.reboa);
  expect(response?.ok()).toBeTruthy();
  await expect(page.getByText("Interned in the United States at OSS recruitment", { exact: true }).first()).toBeVisible();
  await expect(page.getByText("Italian Merchant Marine", { exact: true }).first()).toBeVisible();
  await expect(page.getByText("Employer not identified by the source.", { exact: true }).first()).toBeVisible();
});

test("Reddick's Hood employment and Read's concurrent civilian roles resolve directly", async ({ request }) => {
  const [reddick, read] = await Promise.all([request.get(routes.reddick), request.get(routes.read)]);
  expect(reddick.ok()).toBeTruthy();
  expect(read.ok()).toBeTruthy();
  expect(await reddick.text()).toContain("Professor of Economics and Sociology");
  expect(await reddick.text()).toContain("The Touchstone (1939)");
  expect(await read.text()).toContain("American Historical Association");
  expect(await read.text()).toContain("University of Pennsylvania");
});

test("the profile omits sensitive index notes from rendered HTML", async ({ request }) => {
  const response = await request.get(routes.redacted);
  expect(response.ok()).toBeTruthy();
  const html = await response.text();
  expect(html).toContain("[note withheld]");
  expect(html).not.toMatch(/\bdental\b/i);
});

test("the oil company category remains a shareable direct route", async ({ page }) => {
  const response = await page.goto("./oil-companies/");
  expect(response?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { level: 1, name: "People who worked for oil companies" })).toBeVisible();
});
