import { expect, test } from "@playwright/test";

const staged = process.env.BEFORE_OSS_EXPECT_BOX673 === "1";
const earlier = "Earlier pre-OSS affiliations";
const other = "Other documented affiliations and occupations";
const immediate = "Immediate pre-OSS affiliation";
const civilian = "Last civilian employer before service";

test("Salomon's earlier posts are distinct from an immediate predecessor", async ({ page }) => {
  expect((await page.goto("./people/7f39bd25-1be6-5f10-b07b-9fdad6b3df7f/"))?.ok()).toBeTruthy();
  const history = page.getByRole("region", { name: earlier });
  const colonial = history.getByRole("link", { name: "Hamburgisches Kolonialinstitut", exact: true });
  test.skip(!staged && !(await colonial.count()), "Box 673 is not in this snapshot.");
  await expect(colonial).toBeVisible();
  await expect(history).toContainText("Swarthmore College");
  await expect(history).toContainText("Bryn Mawr College");
  await expect(page.getByRole("region", { name: "Evidence and citations" })).toContainText("not a salaried archival appointment");
  for (const name of [immediate, civilian]) {
    await expect(page.getByRole("region", { name })).not.toContainText(/Bryn Mawr|Swarthmore|Warburg/);
  }
});

test("the Wisconsin appointments remain qualified and not immediate for Salz", async ({ page }) => {
  expect((await page.goto("./people/aaf77cba-1358-573f-aa90-92831573ab8b/"))?.ok()).toBeTruthy();
  const history = page.getByRole("region", { name: other });
  test.skip(!staged && !(await history.count()), "Box 673 is not in this snapshot.");
  await expect(history).toContainText("French and Italian graduate assistant");
  await expect(history).toContainText("Part-time instructor in French");
  await expect(history.getByText("medium", { exact: true })).toHaveCount(2);
  for (const name of [immediate, civilian]) {
    await expect(page.getByRole("region", { name })).not.toContainText("Wisconsin");
  }
});

test("Salvage's February Army date does not date his field-artillery posting", async ({ page }) => {
  expect((await page.goto("./people/9ae95c99-0ca8-5830-b97e-39b7c9ef530a/"))?.ok()).toBeTruthy();
  const history = page.getByRole("region", { name: other });
  const correction = history.getByText(/unit tenure not dated/);
  test.skip(!staged && !(await correction.count()), "Box 673 is not in this snapshot.");
  await expect(history).toContainText("258th Field Artillery");
  await expect(correction.first()).toBeVisible();
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("258th Field Artillery");
});

test("Salvaggio's Army-name discrepancy is visible without a misattributed occupation", async ({ page }) => {
  expect((await page.goto("./people/95a1764c-5f04-50ee-b8f3-bde8c4d23d2e/"))?.ok()).toBeTruthy();
  const conflict = page.getByRole("region", { name: "Evidence conflicts" });
  test.skip(!staged && !(await conflict.count()), "Box 673 is not in this snapshot.");
  await expect(conflict).toContainText("substantively different name");
  await expect(conflict).toContainText("1946 card");
  await expect(page.getByRole("region", { name: other })).toHaveCount(0);
});
