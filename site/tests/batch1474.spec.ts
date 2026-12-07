import { expect, test } from "@playwright/test";
import { readPeopleSnapshotText } from "./people-fixture";

test.skip(!readPeopleSnapshotText().includes("The 1945 instruction does not establish student status at this earlier intake"),
  "Box 738 is not in this snapshot");

test("Box 738 distinguishes dated Army intake from unsupported study", async ({ page }) => {
  for (const id of ["517ae32b-7d4d-5e02-b343-3880bce29efd", "3cff2499-5048-5ad8-8cf2-1bce1df468de"]) {
    expect((await page.goto(`./people/${id}/`))?.ok()).toBeTruthy();
    const main = page.getByRole("main");
    await expect(main).toContainText("Army intake");
    await expect(main).not.toContainText("Student; institution not identified");
    await expect(main.getByRole("region", { name: "Last civilian employer before service" })).toContainText("No reliable pre-OSS employer");
  }
  await expect(page.getByRole("main")).toContainText("John J. Starahs Jr.");
});

test("Box 738 does not turn an unresolved candidate into a verified employer", async ({ page }) => {
  for (const id of ["b74bab57-e9fd-5a9c-9a1d-a7aec253b51a", "912bd31a-6602-52fb-ac5c-5daf75acbf29"]) {
    expect((await page.goto(`./people/${id}/`))?.ok()).toBeTruthy();
    const main = page.getByRole("main");
    await expect(main).toContainText("ambiguous");
    await expect(main.getByRole("region", { name: "Last civilian employer before service" })).toContainText("No reliable pre-OSS employer");
    await expect(main.getByText(/Assistant to the regional director \(candidate\)|English professor \(candidate\)/)).toHaveCount(0);
  }
});

test("Box 738 preserves George Stapleton's Detroit work without asserting a transfer", async ({ page }) => {
  expect((await page.goto("./people/859580c6-0048-552b-977c-e2eb454221cf/"))?.ok()).toBeTruthy();
  const main = page.getByRole("main");
  await expect(main).toContainText("Clerk of the Courts of Detroit");
  await expect(main).toContainText("U.S. Army service in World War I (reported)");
  await expect(main.getByRole("region", { name: "Immediate pre-OSS affiliation" })).toContainText("No reviewed claim");
});
