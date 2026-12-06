import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX710 !== "1" && !sources.includes("price.pdf#page=13"),
  "Box 710 evidence is not in this public snapshot");

test("Box 710 makes Morris Siegel's studies and earlier work visible without asserting a transfer", async ({ page }) => {
  expect((await page.goto("./people/29ddcb1d-ba29-58f1-91f1-e2885371d026/"))?.ok()).toBeTruthy();
  const affiliations = page.getByRole("region", { name: "Other documented affiliations and occupations" });
  await expect(affiliations).toContainText("City College of New York");
  await expect(affiliations).toContainText("Family restaurant manager");
  await expect(affiliations).toContainText("Taxicab driver");
  await expect(affiliations).toContainText("Office of the Coordinator of Inter-American Affairs");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("Office of the Coordinator");
});

test("Box 710 displays Siegel's unnamed school as student status", async ({ page }) => {
  expect((await page.goto("./people/807a741b-5148-5a24-bf36-13e43605464b/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { name: "Student category; school not identified", exact: true })).toBeVisible();
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("Student category");
});

test("Box 710 preserves Signal / Section and both damaged Army entries without inventing roles", async ({ page }) => {
  for (const id of ["f62c2ef6-e77e-5868-87c4-d1850f826c8a", "601c9fb5-0ad3-5419-9a93-d1223b59ba8a", "2b3ebbe8-b9c6-5577-8bd0-156b87241072"]) {
    expect((await page.goto(`./people/${id}/`))?.ok()).toBeTruthy();
    await expect(page.getByRole("heading", { name: "United States Army", exact: true })).toHaveCount(0);
  }
});
