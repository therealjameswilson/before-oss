import { expect, test } from "@playwright/test";

test("Chlorinda Russo’s War Department employment is separate from her OSS title", async ({ page }) => {
  expect((await page.goto("./people/7951486d-e7f9-5138-818b-96918e74b8b5/"))?.ok()).toBeTruthy();
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  const employer = immediate.getByRole("link", { name: "United States War Department, Office of the Chief of Engineers", exact: true });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX668 !== "1" && !(await employer.count()), "Box 668 is not in this snapshot.");
  await expect(employer).toBeVisible();
  await expect(immediate).toContainText("Civilian employee; title not stated");
  await expect(immediate).not.toContainText("OSS secretary");
  await expect(page.getByRole("complementary", { name: "Profile facts and archival status" }))
    .toContainText(/civilian professional or administrative grade/i);
});

test("Joseph Russo’s PM reporting follows the Sunday Herald without a false end date", async ({ page }) => {
  expect((await page.goto("./people/bd673867-a022-51d0-8006-d187c897da8e/"))?.ok()).toBeTruthy();
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  const newspaper = immediate.getByRole("link", { name: "PM (New York newspaper)", exact: true });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX668 !== "1" && !(await newspaper.count()), "Box 668 is not in this snapshot.");
  await expect(newspaper).toBeVisible();
  await expect(immediate).toContainText("departure date unknown");
  await expect(immediate).not.toContainText("Through 1943-03-01");
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  await expect(earlier.getByRole("link", { name: "Bridgeport Sunday Herald", exact: true })).toBeVisible();
});

test("Alexander Russo’s Navy recruiting role does not prove an OSS handoff", async ({ page }) => {
  expect((await page.goto("./people/efface03-c4b9-5bb8-b19c-56406d7a7c4a/"))?.ok()).toBeTruthy();
  const other = page.getByRole("region", { name: "Other documented affiliations and occupations" });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX668 !== "1" && !(await other.count()), "Box 668 is not in this snapshot.");
  await expect(other.getByRole("link", { name: "Pratt Institute", exact: true })).toBeVisible();
  await expect(other).toContainText("Graphic artist in Navy recruiting");
  await expect(other).not.toContainText("Through 1942");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("Navy recruiting");
});

test("William H. Russell’s exact Army identifier still supports his dated intake", async ({ page }) => {
  expect((await page.goto("./people/4430b0e9-182f-5e44-bd4a-7dbc9a05c716/"))?.ok()).toBeTruthy();
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX668 !== "1" && !(await earlier.count()), "Box 668 is not in this snapshot.");
  await expect(earlier).toContainText("1940-09-16");
  await expect(earlier).toContainText("Office-machine operator category");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("Office-machine");
});
