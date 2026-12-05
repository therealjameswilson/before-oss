import { expect, test } from "@playwright/test";

const routes = {
  rioch: "./people/bf06d5e8-a357-576e-bda8-88847a6dddf2/",
  ripley: "./people/b9cad525-1f13-50c1-8e25-1138618cab61/",
  riplow: "./people/855d1fe6-dd0c-5d54-88d2-a9e3bd462692/",
  riess: "./people/81ed6129-6f9c-59b5-b939-8843db3313cb/",
};

test("Batch 1382 publishes index, inspection and evidence coverage separately", async ({ request }) => {
  const response = await request.get("./data/stats.json");
  expect(response.ok()).toBeTruthy();
  expect(await response.json()).toMatchObject({
    source_rows: 23_978,
    person_entities: 23_932,
    research_attempted_people: 23_932,
    source_inspected_people: 23_932,
    archival_review_assessed_people: 23_932,
    verified_employer_people: 811,
    verified_affiliation_people: 2_137,
    published_claims: 16_267,
  });
});

test("Rioch's last civilian job is distinct from her earlier institutional work", async ({ page }) => {
  const response = await page.goto(routes.rioch);
  expect(response?.ok()).toBeTruthy();
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  const civilian = page.getByRole("region", { name: "Last civilian employer before service" });
  await expect(immediate.getByText("Acting director, pediatric psychiatric clinic")).toBeVisible();
  await expect(civilian.getByText("Acting director, pediatric psychiatric clinic")).toBeVisible();
  await expect(page.getByText("Medical and surgical intern; assistant in surgery and surgical research", { exact: true }).first()).toBeVisible();
  await expect(page.getByText("Assessment of Men: Selection of Personnel for the Office of Strategic Services", { exact: true }).first()).toBeVisible();
});

test("Ripley's universities and expedition do not replace the National Museum", async ({ page }) => {
  const response = await page.goto(routes.ripley);
  expect(response?.ok()).toBeTruthy();
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  await expect(immediate.getByText("Assistant curator of birds", { exact: true })).toBeVisible();
  await expect(page.getByText("Denison-Crockett South Pacific Expedition", { exact: true }).first()).toBeVisible();
  await expect(page.getByText("Undergraduate biology student", { exact: true }).first()).toBeVisible();
});

test("Riplow's initial Army unit is not listed as immediate", async ({ page }) => {
  const response = await page.goto(routes.riplow);
  expect(response?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" }))
    .toContainText("No reviewed claim currently meets the publication threshold.");
  await expect(page.getByText("Army service in an unnamed tank destroyer unit", { exact: true }).first()).toBeVisible();
});

test("Riess's newspaper records exist without making his application an appointment", async ({ page }) => {
  const response = await page.goto(routes.riess);
  expect(response?.ok()).toBeTruthy();
  await expect(page.getByText("Paris-soir", { exact: true }).first()).toBeVisible();
  await expect(page.getByText("12-Uhr-Blatt", { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" }))
    .toContainText("No reviewed claim currently meets the publication threshold.");
});

test("the oil-company category remains a direct link and excludes the postwar Ripkowski lead", async ({ page }) => {
  const response = await page.goto("./oil-companies/");
  expect(response?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { level: 1, name: "People who worked for oil companies" })).toBeVisible();
  await expect(page.getByRole("link", { name: /Raymond J\.? Ripkowski/ })).toHaveCount(0);
});
