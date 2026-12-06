import { expect, test } from "@playwright/test";

test("Rundt’s NBC employment does not erase the disputed Army field", async ({ page }) => {
  expect((await page.goto("./people/d4ef3a74-bf70-5124-b43c-4e8b6321345c/"))?.ok()).toBeTruthy();
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  const employer = earlier.getByRole("link", { name: "National Broadcasting Company", exact: true });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX666 !== "1" && !(await employer.count()), "Box 666 is not in this snapshot.");
  await expect(employer).toBeVisible();
  await expect(earlier).toContainText("Member of the NBC listening staff");
  await expect(page.getByRole("region", { name: "Evidence conflicts" })).toContainText("exact printed Army field matches a different name");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("NBC");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("NBC");
});

test("Runkle’s three earlier schools are not military or civilian employers", async ({ page }) => {
  expect((await page.goto("./people/90f822c4-aa34-514f-91c0-ec5e6ca58140/"))?.ok()).toBeTruthy();
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  const paris = earlier.getByRole("link", { name: "École libre des sciences politiques (Sciences Po)", exact: true });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX666 !== "1" && !(await paris.count()), "Box 666 is not in this snapshot.");
  await expect(paris).toBeVisible();
  await expect(earlier.getByRole("link", { name: "Culver Military Academy", exact: true })).toBeVisible();
  await expect(earlier.getByRole("link", { name: "Dartmouth College", exact: true })).toBeVisible();
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  await expect(immediate).toContainText("transfer date unverified");
  await expect(immediate).not.toContainText("Through 1944");
  await expect(immediate.getByRole("link", { name: "United States Army", exact: true }))
    .toHaveAttribute("href", /88f946fc-9ea2-552a-acfa-28ff6fb4ad06\/$/);
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("Dartmouth College");
});

test("Ruggles’s Harvard doctorate is study, with the original organization URL", async ({ page }) => {
  expect((await page.goto("./people/08aa0c81-74f5-5e51-8124-d87af605ee02/"))?.ok()).toBeTruthy();
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  const degree = immediate.getByText("Economics student; BA, MA and PhD", { exact: true });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX666 !== "1" && !(await degree.count()), "Box 666 is not in this snapshot.");
  await expect(degree).toBeVisible();
  await expect(immediate.getByRole("link", { name: "Harvard University", exact: true }))
    .toHaveAttribute("href", /61cfd0db-959e-546e-8bc1-d0cd9784de4a\/$/);
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("Harvard University");
});

test("Rumph’s dated Army service does not establish an immediate OSS transfer", async ({ page }) => {
  expect((await page.goto("./people/f3214666-19d2-56e9-8db7-26845878e713/"))?.ok()).toBeTruthy();
  const prior = page.getByRole("region", { name: "Other documented affiliations and occupations" });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX666 !== "1" && !(await prior.count()), "Box 666 is not in this snapshot.");
  await expect(prior).toContainText("1935-08-15");
  await expect(prior).toContainText("Warrant officer; unit not established");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("Army");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("Army");
});
