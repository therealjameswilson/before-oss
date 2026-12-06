import { expect, test } from "@playwright/test";

const staged = process.env.BEFORE_OSS_EXPECT_BOX680 === "1";
const immediate = "Immediate pre-OSS affiliation";
const civilian = "Last civilian employer before service";
const earlier = "Earlier pre-OSS affiliations";
const observed = "Other documented affiliations and occupations";

test("Scariano's employers are distinct from study, writing and candidate training", async ({ page }) => {
  expect((await page.goto("./people/050e6576-a019-5208-a859-b11a5ed0de99/"))?.ok()).toBeTruthy();
  const work = page.getByRole("region", { name: earlier });
  test.skip(!staged && !(await work.getByText(/Burnham City Hospital/).count()), "Box 680 is not in this snapshot.");
  await expect(work).toContainText("George Washington University");
  await expect(work).toContainText("Burnham City Hospital");
  await expect(work).toContainText("Student newspaper contributor");
  await expect(work).toContainText("Tenth Candidates Class, Quantico");
  await expect(work).not.toContainText("Georgetown");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Capitol Police");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Quantico");
  await work.getByRole("link", { name: /Capitol Police/ }).click();
  await expect(page.getByRole("heading", { level: 1, name: /Capitol Police/ })).toBeVisible();
});

test("the two Charles Sawyer records stay separate despite the protected-field match", async ({ page }) => {
  expect((await page.goto("./people/4bd9842f-7cf0-53b5-afaf-ba62541d719e/"))?.ok()).toBeTruthy();
  const conflicts = page.getByRole("region", { name: "Evidence conflicts" });
  test.skip(!staged && !(await conflicts.getByText(/full protected field/).count()), "Box 680 is not in this snapshot.");
  await expect(conflicts).toContainText(/full protected field selects an Army card for Charles H\. Sawyer/);
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Worcester Art Museum");
  expect((await page.goto("./people/fca5554b-2369-5282-a7b1-13efb722264b/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: immediate })).toContainText("May 12, 1944");
  await expect(page.getByRole("region", { name: civilian })).toContainText("Worcester Art Museum");
  await expect(page.getByRole("region", { name: earlier })).toContainText("June 21, 1943");
});

test("Gulf Oil is documented earlier work and remains on the Oil Companies page", async ({ page }) => {
  expect((await page.goto("./people/8968d6b3-2a4d-55ac-8409-febec51eb6ba/"))?.ok()).toBeTruthy();
  const work = page.getByRole("region", { name: earlier });
  test.skip(!staged && !(await work.getByText("Gulf Oil Corporation", { exact: true }).count()), "Box 680 is not in this snapshot.");
  await expect(work).toContainText("Gulf Oil Corporation");
  await expect(work).toContainText("July 27, 1942");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Gulf Oil");
  expect((await page.goto("./oil-companies/"))?.ok()).toBeTruthy();
  await expect(page.locator("main")).toContainText("Alan M Scaiff");
});

test("Scamporino's legal colleague is not an invented firm or a dated final employer", async ({ page }) => {
  expect((await page.goto("./people/252cb7cb-c4b3-5327-a1fb-fd5d105b8351/"))?.ok()).toBeTruthy();
  const work = page.getByRole("region", { name: earlier });
  test.skip(!staged && !(await work.getByText(/Boston University/).count()), "Box 680 is not in this snapshot.");
  await expect(work).toContainText("Boston University");
  await expect(work).toContainText("Emilio Daddario");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText(/lawyer|War Department/);
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Daddario");
});

test("the Pantelli work category is not attributed to the separate Pateli filing", async ({ page }) => {
  expect((await page.goto("./people/7242b721-dd10-5170-899e-4b6dcf6e3d67/"))?.ok()).toBeTruthy();
  const work = page.getByRole("region", { name: observed });
  test.skip(!staged && !(await work.getByText(/Firemen other than process firemen/).count()), "Box 680 is not in this snapshot.");
  await expect(work).toContainText("Firemen other than process firemen category");
  await expect(page.locator("main")).toContainText("Pateli Scarveliaci");
  expect((await page.goto("./people/6f7bde48-8581-570e-b0dc-591237256bd9/"))?.ok()).toBeTruthy();
  await expect(page.locator("main")).toContainText("Pantelli Scaravelaci");
  await expect(page.locator("main")).not.toContainText("Firemen other than process firemen category");
});
