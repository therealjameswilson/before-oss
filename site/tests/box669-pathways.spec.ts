import { expect, test } from "@playwright/test";

const earlier = "Earlier pre-OSS affiliations";
const immediate = "Immediate pre-OSS affiliation";
const civilian = "Last civilian employer before service";

test("Ellis Ryan's early work stays separate from the Toledo venture and Army posting", async ({ page }) => {
  expect((await page.goto("./people/f0157487-6555-5d5e-a7d6-cc6e73a4ff0f/"))?.ok()).toBeTruthy();
  const prior = page.getByRole("region", { name: earlier });
  const deckhand = prior.getByRole("heading", { name: "Lake-freighter deckhand", exact: true });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX669 !== "1" && !(await deckhand.count()), "Box 669 is not in this snapshot.");
  await expect(deckhand).toBeVisible();
  await expect(prior).toContainText("General Electric");
  await expect(prior).toContainText("Ohio State");
  await expect(page.getByRole("region", { name: immediate })).toContainText("Randolph Field");
  const last = page.getByRole("region", { name: civilian });
  await expect(last).toContainText("Toledo Ice House");
  await expect(last).not.toContainText("Through 1942-06");
});

test("Joseph Ryan Jr.'s UCLA certificate does not date his Air Forces detail", async ({ page }) => {
  expect((await page.goto("./people/2a6693af-f97c-554d-a5af-9caf9e04e0da/"))?.ok()).toBeTruthy();
  const other = page.getByRole("region", { name: "Other documented affiliations and occupations" });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX669 !== "1" && !(await other.count()), "Box 669 is not in this snapshot.");
  await expect(other).toContainText("Physics and meteorology certificate");
  await expect(other).toContainText("1943");
  const pathway = page.getByRole("region", { name: immediate });
  await expect(pathway).toContainText("Army Air Forces");
  await expect(pathway).toContainText("detail dates not stated");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("UCLA");
});

test("Louis Ruzich's variant is visible without treating a draft date as a posting date", async ({ page }) => {
  expect((await page.goto("./people/ae48bbd3-2e21-53a7-93a5-5d14a85fbd21/"))?.ok()).toBeTruthy();
  const conflict = page.getByRole("region", { name: "Evidence conflicts" });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX669 !== "1" && !(await conflict.count()), "Box 669 is not in this snapshot.");
  await expect(conflict).toContainText("Louie");
  const pathway = page.getByRole("region", { name: earlier });
  await expect(pathway).toContainText("Corps of Engineers");
  await expect(pathway).toContainText("posting dates unknown");
  await expect(pathway).not.toContainText("From 1941-12-16");
});

test("Rutherfurd's rowing association is qualified and not shown as employment", async ({ page }) => {
  expect((await page.goto("./people/8ed80169-761b-5a6c-bc6b-b58d8b0ea8c5/"))?.ok()).toBeTruthy();
  const prior = page.getByRole("region", { name: earlier });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX669 !== "1" && !(await prior.count()), "Box 669 is not in this snapshot.");
  await expect(prior).toContainText("Competitive rower");
  await expect(prior).toContainText("professional affiliation");
  await expect(prior).toContainText("medium");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Rowing");
  await expect(page.getByRole("heading", { level: 1 })).toContainText("Winthrop Rutherford");
});
