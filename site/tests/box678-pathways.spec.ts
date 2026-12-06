import { expect, test } from "@playwright/test";

const staged = process.env.BEFORE_OSS_EXPECT_BOX678 === "1";
const immediate = "Immediate pre-OSS affiliation";
const civilian = "Last civilian employer before service";
const earlier = "Earlier pre-OSS affiliations";
const observed = "Other documented affiliations and occupations";
const evidence = "Evidence and citations";

test("Saros has a dated AHEPA affiliation without an invented law firm", async ({ page }) => {
  expect((await page.goto("./people/5b08dee2-41f8-5003-a1a9-6e41776ccbc5/"))?.ok()).toBeTruthy();
  const proof = page.getByRole("region", { name: evidence });
  test.skip(!staged && !(await proof.getByText("District lieutenant governor").count()), "Box 678 is not in this snapshot.");
  const context = page.getByRole("region", { name: observed });
  await expect(context).toContainText("Syracuse convention delegate");
  await expect(context).toContainText("District lieutenant governor");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText(/attorney|AHEPA/i);
});

test("Sartiano's roster matches OCS class, not a final employer or day of transfer", async ({ page }) => {
  expect((await page.goto("./people/c9f76929-cf52-573a-a464-41148eda08ea/"))?.ok()).toBeTruthy();
  const first = page.getByRole("region", { name: immediate });
  test.skip(!staged && !(await first.getByText(/257-43/).count()), "Box 678 is not in this snapshot.");
  await expect(first).toContainText("257-43");
  await expect(page.getByRole("region", { name: earlier })).toContainText("accordion instructor and bandleader");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("accordion");
});

test("Sarvis's faculty evidence and Saull/Saul names are not conflated", async ({ page }) => {
  expect((await page.goto("./people/3f39b1a3-b47e-54c0-bd11-1a9ef2416aa2/"))?.ok()).toBeTruthy();
  const claim = page.getByRole("region", { name: evidence });
  test.skip(!staged && !(await claim.getByText(/Bryon and the initial E/).count()), "Box 678 is not in this snapshot.");
  await expect(page.getByRole("region", { name: earlier })).toContainText("assistant professor of psychology");
  const last = page.getByRole("region", { name: civilian });
  await expect(last).toContainText("Other documented employment appears on this profile.");
  await expect(last).not.toContainText("No reliable pre-OSS employer");
  expect((await page.goto("./people/7987e57b-abc9-57c7-8385-2e926b655ed7/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: earlier })).toHaveCount(0);
});

test("the two Earl filings remain linked for comparison, without importing a candidate job", async ({ page }) => {
  expect((await page.goto("./people/d1342f43-0948-5c2f-839b-534a3a08c003/"))?.ok()).toBeTruthy();
  const peer = page.getByRole("link", { name: "Earl Saterfield", exact: true });
  test.skip(!staged && !(await peer.count()), "Box 678 is not in this snapshot.");
  await expect(peer).toBeVisible();
  await peer.click();
  await expect(page.getByRole("link", { name: "Earl Satagofiel", exact:true })).toBeVisible();
  await expect(page.getByRole("region", { name: observed })).toHaveCount(0);
});
