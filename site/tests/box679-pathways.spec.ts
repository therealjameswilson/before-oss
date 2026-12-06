import { expect, test } from "@playwright/test";

const staged = process.env.BEFORE_OSS_EXPECT_BOX679 === "1";
const immediate = "Immediate pre-OSS affiliation";
const civilian = "Last civilian employer before service";
const earlier = "Earlier pre-OSS affiliations";
const observed = "Other documented affiliations and occupations";

test("Savoldi's 1930 Bears contract is visible as earlier employment", async ({ page }) => {
  expect((await page.goto("./people/c10592a8-6d9e-5673-bf46-5296b828d186/"))?.ok()).toBeTruthy();
  const context = page.getByRole("region", { name: earlier });
  test.skip(!staged && !(await context.getByRole("link", { name: "Chicago Bears", exact: true }).count()), "Box 679 is not in this snapshot.");
  await expect(page.getByRole("heading", { name: "Joseph Savoldi Jr.", level: 1 })).toBeVisible();
  await expect(page.getByText(/Joseph Anthony Savoldi/).first()).toBeVisible();
  await expect(context).toContainText("Professional football player");
  await expect(context).toContainText("Student and varsity football player");
  await expect(context).toContainText(/professional wrestler/i);
  await expect(page.getByRole("heading", { name: /Earlier work is documented/ })).toBeVisible();
  await expect(page.getByRole("region", { name: immediate })).not.toContainText(/wrestler|Chicago Bears/i);
  await expect(page.getByRole("region", { name: civilian })).toContainText("Other documented employment");
  await context.getByRole("link", { name: "Chicago Bears", exact: true }).click();
  await expect(page.getByRole("heading", { name: "Chicago Bears", exact: true })).toBeVisible();
});

test("Carleton Savage's canal work is unnamed and Colby is not shown as the immediate workplace", async ({ page }) => {
  expect((await page.goto("./people/78df631a-e425-533b-b28c-f3cd43a29952/"))?.ok()).toBeTruthy();
  const context = page.getByRole("region", { name: earlier });
  test.skip(!staged && !(await context.getByText(/reported early Panama Canal/).count()), "Box 679 is not in this snapshot.");
  await expect(context).toContainText("Colby College");
  await expect(context).toContainText("Employer not identified by the source");
  await expect(page.getByRole("heading", { name: /Earlier work is documented/ })).toBeVisible();
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Colby");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("No reliable pre-OSS employer");
});

test("Sauro's Army entry is a separate dated observation from the commission", async ({ page }) => {
  expect((await page.goto("./people/1e5f34f1-f4c6-59a4-9e48-11271cb21fc8/"))?.ok()).toBeTruthy();
  const context = page.getByRole("region", { name: earlier });
  test.skip(!staged && !(await context.getByText("Army entry", { exact: true }).count()), "Box 679 is not in this snapshot.");
  await expect(context).toContainText("the commission followed at an unspecified date");
  await expect(page.getByRole("region", { name: immediate })).toContainText("commissioned later");
  await expect(page.getByRole("region", { name: civilian })).toContainText("Essex County Park Commission");
});

test("Hollas remains an index note on Anthony, not a guessed alias or a Thomas Savino field", async ({ page }) => {
  expect((await page.goto("./people/2cfcaead-58fb-5f7e-bd2d-ba8e2bfc230e/"))?.ok()).toBeTruthy();
  const index = page.getByRole("region", { name: "How the person appears in the index" });
  test.skip(!staged && !(await index.count()), "Box 679 is not in this snapshot.");
  await expect(index).toContainText("Hollas");
  expect((await page.goto("./people/f42c11eb-60cf-53b3-8b49-5fe219c8f6dc/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: "How the person appears in the index" })).not.toContainText("Hollas");
  await expect(page.getByRole("region", { name: observed })).toContainText("Route workers category");
});
