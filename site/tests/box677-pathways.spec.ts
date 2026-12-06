import { expect, test } from "@playwright/test";

const staged = process.env.BEFORE_OSS_EXPECT_BOX677 === "1";
const immediate = "Immediate pre-OSS affiliation";
const civilian = "Last civilian employer before service";
const other = "Other documented affiliations and occupations";
const evidence = "Evidence and citations";

test("Cheeloo's documented professorship is not represented as Sargent's last job", async ({ page }) => {
  expect((await page.goto("./people/453e14af-8b21-5af6-8841-87900dde35ee/"))?.ok()).toBeTruthy();
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  test.skip(!staged && !(await earlier.count()), "Box 677 is not in this snapshot.");
  await expect(earlier).toContainText("Cheeloo University");
  await expect(page.getByRole("region", { name: evidence })).toContainText("Chengtu in 1941");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Cheeloo University");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Cheeloo University");
});

test("Sapp's class and staff role are not declared immediate", async ({ page }) => {
  expect((await page.goto("./people/bf81f034-771c-5096-bf36-36a88fda381c/"))?.ok()).toBeTruthy();
  const observed = page.getByRole("region", { name: other });
  test.skip(!staged && !(await observed.getByText("Civilian flight trainee, Class 43-W-4", { exact:true }).count()), "Box 677 is not in this snapshot.");
  await expect(observed).toContainText("Civilian flight trainee, Class 43-W-4");
  await expect(observed).toContainText("WASP Staff Executive");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Staff Executive");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Civilian flight trainee");
});

test("Sardella's Company B roster does not establish the transfer sequence", async ({ page }) => {
  expect((await page.goto("./people/975c48a2-a7a0-5847-a777-d8ba62bb3ac9/"))?.ok()).toBeTruthy();
  const observed = page.getByRole("region", { name: other });
  test.skip(!staged && !(await observed.count()), "Box 677 is not in this snapshot.");
  await expect(observed).toContainText("Private, Company B");
  await expect(page.getByRole("region", { name: evidence })).toContainText("relation to OSS are unknown");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Company B");
});

test("the filling-station-or-parking code does not put Sare in Oil Companies", async ({ page }) => {
  expect((await page.goto("./people/bd18b5bf-eff9-54a9-8ae2-869e932a75bb/"))?.ok()).toBeTruthy();
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  test.skip(!staged && !(await earlier.count()), "Box 677 is not in this snapshot.");
  await expect(earlier).toContainText("Filling station or parking lot");
  expect((await page.goto("./oil-companies/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("link", { name: "Robert E Sare" })).toHaveCount(0);
});
