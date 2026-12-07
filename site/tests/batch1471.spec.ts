import { readPeopleSnapshotText } from "./people-fixture";
import { expect, test } from "@playwright/test";

test.skip(!readPeopleSnapshotText().includes("Junior officer before Free Thai appointment"), "Box 735 is not in this snapshot");

test("Box 735 distinguishes Srivicharn's Thai Army service, study, and Free Thai commission", async ({ page }) => {
  expect((await page.goto("./people/09b75d60-426c-5791-b9ff-6da5e5c15729/"))?.ok()).toBeTruthy();
  const main=page.getByRole("main");
  await expect(main).toContainText("Royal Thai Army");
  await expect(main).toContainText("Massachusetts Institute of Technology");
  await expect(main).toContainText("December 1942");
  await expect(main.getByRole("region",{name:"Immediate pre-OSS affiliation"})).toContainText("No reviewed claim");
  await expect(main.getByRole("region",{name:"Last civilian employer before service"})).not.toContainText("Massachusetts Institute");
});

test("Box 735 corrects Srivardhana's contemporary locator without making Carnegie an employer", async ({ page }) => {
  expect((await page.goto("./people/ee345694-fb4f-514b-948c-ce155de19d9f/"))?.ok()).toBeTruthy();
  const main=page.getByRole("main");
  await expect(main).toContainText("Carnegie Institute of Technology");
  await expect(main).toContainText("printed p. 4");
  await expect(main.getByRole("region",{name:"Last civilian employer before service"})).not.toContainText("Carnegie");
});

test("Box 735 keeps Stadler's United Press and CBS chronology qualified", async ({ page }) => {
  expect((await page.goto("./people/4338c90d-460f-56b0-9367-ad0ceb83c52f/"))?.ok()).toBeTruthy();
  const main=page.getByRole("main");
  await expect(main).toContainText("United Press");
  await expect(main).toContainText("Columbia Broadcasting System");
  await expect(main).toContainText("Madrid correspondent (possible index match)");
  await expect(main.getByRole("region",{name:"Immediate pre-OSS affiliation"})).toContainText("No reviewed claim");
});
