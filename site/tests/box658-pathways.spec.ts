import { expect, test } from "@playwright/test";

test("Kermit Roosevelt’s academic roles remain separate from a disputed last appointment", async ({ page }) => {
  expect((await page.goto("./people/221b804d-039b-5da1-ad65-c62ea650a63b/"))?.ok()).toBeTruthy();
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  const huntington = earlier.getByRole("link", { name: "Huntington Library", exact: true });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX658 !== "1" && !(await huntington.count()), "Box 658 review is not in this snapshot.");
  await expect(huntington).toBeVisible();
  await expect(earlier.getByRole("link", { name: "Harvard University", exact: true })).toBeVisible();
  await expect(earlier.getByRole("link", { name: "California Institute of Technology", exact: true })).toBeVisible();
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("California Institute of Technology");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("Harvard University");
  await expect(page.getByText("The last appointment immediately before Kermit Roosevelt Jr.’s OSS service is not established.", { exact: true }).first()).toBeVisible();
});

test("Elmo Roper’s federal appointments do not make his polling firm his immediate predecessor", async ({ page }) => {
  expect((await page.goto("./people/3b81d781-de7c-535f-a75f-12a4adac0cf1/"))?.ok()).toBeTruthy();
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  const consultant = earlier.getByText("Purchases Division consultant", { exact: true });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX658 !== "1" && !(await consultant.count()), "Box 658 review is not in this snapshot.");
  await expect(consultant).toBeVisible();
  await expect(earlier.getByText("Deputy Coordinator", { exact: true })).toBeVisible();
  await expect(earlier.getByText("Loaned survey-research staff member", { exact: true })).toBeVisible();
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("Roper Organization");
});
