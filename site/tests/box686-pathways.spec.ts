import { expect, test } from "@playwright/test";

const staged = process.env.BEFORE_OSS_EXPECT_BOX686 === "1";
const immediate = "Immediate pre-OSS affiliation";
const civilian = "Last civilian employer before service";

test("Scholtz's dated business and intervening civilian status remain separate", async ({ page }) => {
  expect((await page.goto("./people/b9d27a1a-a80f-5f4a-90af-c2a8289cb851/"))?.ok()).toBeTruthy();
  const last = page.getByRole("region", { name: civilian });
  test.skip(!staged && !(await last.getByText("Founder and manager", { exact: true }).count()), "Box 686 is not in this snapshot.");
  await expect(last).toContainText("International Engineering Company");
  await expect(last).toContainText("Listed as manager in 1935 and 1936");
  await expect(page.locator("main")).toContainText("Civilian internee, later repatriated");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("International Engineering Company");
});

test("Schoemer's law-library work, education and earlier legal employer are distinct", async ({ page }) => {
  expect((await page.goto("./people/cb250c15-143e-5b77-b166-66fc7f874ea8/"))?.ok()).toBeTruthy();
  const main = page.locator("main");
  test.skip(!staged && !(await main.getByText("Law librarian", { exact: true }).count()), "Box 686 is not in this snapshot.");
  await expect(main).toContainText("Law student; associate decisions editor");
  await expect(main).toContainText("Townley & Updike");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Townley & Updike");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Fordham");
});

test("Schoepper's post-OSS record and Elwood's postwar employer do not become earlier work", async ({ page }) => {
  expect((await page.goto("./people/dedcadfe-9052-509b-975c-7c8e9cb92bb9/"))?.ok()).toBeTruthy();
  const text = page.locator("main");
  test.skip(!staged && !(await text.getByText(/October 25, 1945, after OSS dissolved/).count()), "Box 686 is not in this snapshot.");
  await expect(text).toContainText("October 25, 1945, after OSS dissolved");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("October 25, 1945");
  expect((await page.goto("./people/451428e2-970f-5f01-8d8d-2ef2fc1b4519/"))?.ok()).toBeTruthy();
  const indexed = page.getByRole("region", { name: "How the person appears in the index" });
  await expect(indexed).toContainText("Schexnayder");
  await expect(indexed).toContainText("Schexmayder");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Shell");
});
