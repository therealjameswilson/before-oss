import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX711 !== "1" && !sources.includes("1966_Book_Complete.pdf#page=27"),
  "Box 711 evidence is not in this public snapshot");

test("Box 711 qualifies the Richmond student and Minnesota wartime training roles", async ({ page }) => {
  expect((await page.goto("./people/e8be247c-8a6b-5266-8de6-e8a5ba6c90f3/"))?.ok()).toBeTruthy();
  const affiliations = page.getByRole("region", { name: "Other documented affiliations and occupations" });
  await expect(affiliations).toContainText("University of Richmond");
  await expect(affiliations).toContainText("U.S. Army specialized training at the University of Minnesota");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("University");
  expect((await page.goto("./people/8f249653-ab5e-5f86-920f-f8c5f3e2dea1/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).not.toContainText("Student and collegiate football player");
});

test("Box 711 retains the pre-OSS Army sequence without a civilian job for Silsby", async ({ page }) => {
  expect((await page.goto("./people/a9a65dd0-3dbc-520f-8597-ad2a9b483022/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).toContainText("Enlisted Reserve Corps service");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("United States Army");
});

test("Box 711 keeps the Silasuvan manuscript from becoming an employer or student claim", async ({ page }) => {
  expect((await page.goto("./people/e52e0a90-bc2e-5ef0-8647-c7bb7a1593e9/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { name: "Choon Silasuvan", exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "University of Michigan", exact: true })).toHaveCount(0);
});
