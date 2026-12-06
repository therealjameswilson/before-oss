import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX714 !== "1" && !sources.includes("MOMA_1933-34_0019_1933-11-22.pdf"),
  "Box 714 evidence is not in this public snapshot");

test("Box 714 separates Lee Simonson's Guild and exhibition roles from an immediate employer", async ({ page }) => {
  expect((await page.goto("./people/26043056-c09d-57e7-b939-317010499744/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Founding member, designer and Theatre Guild director");
  await expect(page.getByRole("main")).toContainText("Director, Exhibition of International Theatre Art");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("Museum of Modern Art");
});

test("Box 714 displays Nathan Sinai's city and university career without asserting a transfer", async ({ page }) => {
  expect((await page.goto("./people/ad79da97-bd5f-5ee2-9adb-3b1f7be9e9a5/"))?.ok()).toBeTruthy();
  const roles = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  await expect(roles).toContainText("Director, Division of Sanitation");
  await expect(roles).toContainText("City health officer");
  await expect(roles).toContainText("Professor of Hygiene and Public Health");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("University of Michigan");
});

test("Box 714 retains both Ronald Simpson entry dates without dating a Troop E transfer", async ({ page }) => {
  expect((await page.goto("./people/46c4071e-393f-5689-816d-8ae8c29bbf31/"))?.ok()).toBeTruthy();
  const conflict = page.getByRole("region", { name: "Evidence conflicts" });
  await expect(conflict).toContainText("October 8, 1940");
  await expect(conflict).toContainText("January 27, 1941");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("Troop E");
});
