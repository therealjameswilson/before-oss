import { expect, test } from "@playwright/test";

const other = "Other documented affiliations and occupations";
const immediate = "Immediate pre-OSS affiliation";
const civilian = "Last civilian employer before service";

test("Sampatacacus's unit is linked without dating his OSS transfer", async ({ page }) => {
  expect((await page.goto("./people/a6616425-2146-5627-912b-446221892a16/"))?.ok()).toBeTruthy();
  const history = page.getByRole("region", { name: other });
  await expect(history).toContainText("Company G, 85th Infantry Regiment");
  await expect(history).toContainText("no posting or departure date");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("85th Infantry");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("manufacturing");
  await expect(page.getByRole("region", { name: "Evidence and citations" })).toContainText("one-vowel difference");
});

test("Sanborn's wartime appointment does not settle his insurer chronology", async ({ page }) => {
  expect((await page.goto("./people/4bb4e0e8-27d0-54e2-aff8-db45a36889bf/"))?.ok()).toBeTruthy();
  const history = page.getByRole("region", { name: other });
  const protection = history.getByText("Industrial plant-protection work", { exact: true });
  await expect(protection).toBeVisible();
  await expect(history).toContainText("Factory Mutual");
  await expect(history).toContainText("Improved Risk Mutuals");
  await expect(history).toContainText("neither source dates or orders the two firms");
  for (const name of [immediate, civilian]) {
    await expect(page.getByRole("region", { name })).not.toContainText(/Factory Mutual|Improved Risk|War Department/);
  }
});

test("the card does not turn Sammarco's broad category into a railroad employer", async ({ page }) => {
  expect((await page.goto("./people/3400ad36-a817-5664-b256-2d1077bdb724/"))?.ok()).toBeTruthy();
  const history = page.getByRole("region", { name: other });
  await expect(history).toContainText("Ticket, station and express agents in transportation");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Transportation");
});
