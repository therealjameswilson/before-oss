import { expect, test } from "@playwright/test";

const staged = process.env.BEFORE_OSS_EXPECT_BOX687 === "1";
const immediate = "Immediate pre-OSS affiliation";
const civilian = "Last civilian employer before service";

test("Schorske's Harvard teaching is distinct from the recruitment out of graduate study", async ({ page }) => {
  expect((await page.goto("./people/d086f590-f86d-5535-8411-aa60aa252f01/"))?.ok()).toBeTruthy();
  const main = page.locator("main");
  test.skip(!staged && !(await main.getByText("Graduate teaching assistant, History I", { exact: true }).count()), "Box 687 is not in this snapshot.");
  await expect(main).toContainText("Graduate teaching assistant, History I");
  await expect(main).toContainText("Columbia University");
  await expect(page.getByRole("region", { name: immediate })).toContainText("Doctoral student in German history");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Graduate teaching assistant");
  await expect(page.getByRole("link", { name: /A Life of Learning/ }).first()).toHaveAttribute("href",
    "https://www.acls.org/wp-content/uploads/2021/11/Haskins_1987_CarlSchorske.pdf#page=13");
});

test("Schoonmaker's wine company stays distinct from magazine bylines", async ({ page }) => {
  expect((await page.goto("./people/f870eeb7-2f90-5575-8a93-fe5ee59c0e4b/"))?.ok()).toBeTruthy();
  const main = page.locator("main");
  test.skip(!staged && !(await main.getByText("Wine writer and contributor", { exact: true }).count()), "Box 687 is not in this snapshot.");
  await expect(main).toContainText("The New Yorker");
  const last = page.getByRole("region", { name: civilian });
  await expect(last).toContainText("Frank Schoonmaker Selections");
  await expect(last).not.toContainText("The New Yorker");
});

test("Schrader's earlier university study is not the named food bureau employer", async ({ page }) => {
  expect((await page.goto("./people/b42ecfc9-b170-5ca9-a1c0-e0dd0e3f45c6/"))?.ok()).toBeTruthy();
  const main = page.locator("main");
  test.skip(!staged && !(await main.getByText("Student of Indology", { exact: true }).count()), "Box 687 is not in this snapshot.");
  await expect(main).toContainText("Utrecht University");
  await expect(page.getByRole("region", { name: civilian })).toContainText("Rijksbureau");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Utrecht");
});

test("a 1946 Army card does not turn into an earlier role", async ({ page }) => {
  expect((await page.goto("./people/e706a118-d204-5d8c-b6fa-15eaf189b3c8/"))?.ok()).toBeTruthy();
  const main = page.locator("main");
  test.skip(!staged && !(await main.getByText(/July 1946 Army card/).count()), "Box 687 is not in this snapshot.");
  await expect(main).toContainText("July 1946 Army card");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("July 1946");
});
