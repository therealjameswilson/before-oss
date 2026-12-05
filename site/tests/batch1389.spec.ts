import { expect, test } from "@playwright/test";

const rodell = "./people/468321a5-f1c1-5a97-91e0-a34d4f9d169d/";
const corn = "./people/694da818-9834-5ca0-b8b0-c09b17afea3b/";
const rockne = "./people/598f0234-1f43-5e74-9bbb-81e1ef7513f7/";

test("release includes all filings and reports named employers separately", async ({ request }) => {
  const response = await request.get("./data/stats.json");
  expect(response.ok()).toBeTruthy();
  expect(await response.json()).toMatchObject({
    source_rows: 23_978,
    person_entities: 23_932,
    research_attempted_people: 23_932,
    verified_employer_people: 810,
    verified_affiliation_people: 2_150,
    published_claims: 16_365,
  });
});

test("Fred Rodell has a cited occupation without the rejected Yale faculty job", async ({ page, request }) => {
  expect((await page.goto(rodell))?.ok()).toBeTruthy();
  await expect(page.getByText("Restaurant porter", { exact: true }).first()).toBeVisible();
  await expect(page.getByText("Alfred Rosenfeld", { exact: false }).first()).toBeVisible();
  await expect(page.getByText("Faculty member; law professor", { exact: true })).toHaveCount(0);
  await expect(page.getByRole("region", { name: "Last civilian employer before service" }))
    .not.toContainText("Yale Law School");
  const response = await request.get("./downloads/affiliations_public.csv");
  const lines = (await response.text()).split("\n").filter((line) => line.includes("468321a5-f1c1-5a97-91e0-a34d4f9d169d"));
  expect(lines.some((line) => line.includes("Restaurant porter"))).toBeTruthy();
  expect(lines.some((line) => line.includes("Yale"))).toBeFalsy();
});

test("Cornelia's qualified predecessor is not an employer at her college", async ({ page }) => {
  expect((await page.goto(corn))?.ok()).toBeTruthy();
  const immediately = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  await expect(immediately).toContainText("Student exchange program worker");
  await expect(immediately).not.toContainText("Smith College");
  await expect(page.getByText("Smith College", { exact: true }).first()).toBeVisible();
});

test("Sverre's merchant assignment is direct and oil list has no inferred workplace", async ({ page }) => {
  expect((await page.goto(rockne))?.ok()).toBeTruthy();
  await expect(page.getByText("Merchant seafarer aboard M/S Pleasantville", { exact: true }).first()).toBeVisible();
  expect((await page.goto("./oil-companies/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { level: 1, name: "People who worked for oil companies" })).toBeVisible();
  await expect(page.getByRole("link", { name: /Roy M\.? Robinson/ })).toHaveCount(0);
});
