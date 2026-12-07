import { readPeopleSnapshotText } from "./people-fixture";
import { expect, test } from "@playwright/test";

test.skip(!readPeopleSnapshotText().includes("The section memorandum identifies Susan C. Carter"), "Box 736 is not in this snapshot");

test("Box 736 shows Stampados's COI role before formal OSS without inventing an earlier employer", async ({ page }) => {
  expect((await page.goto("./people/12a33d31-8539-54fc-8778-9604cd57e62e/"))?.ok()).toBeTruthy();
  const main=page.getByRole("main");
  const immediate=main.getByRole("region",{name:"Immediate pre-OSS affiliation"});
  await expect(immediate).toContainText("Office of the Coordinator of Information");
  await expect(immediate).toContainText("strongly date bounded");
  await expect(main).toContainText("Hellenic Royal Air Force");
  await expect(main.getByRole("region",{name:"Last civilian employer before service"})).toContainText("No reliable pre-OSS employer");
});

test("Box 736 distinguishes Susan Carter's War Department office from her cartography assignment", async ({ page }) => {
  expect((await page.goto("./people/e7d8cb18-535b-5006-8c3c-6d511a997b97/"))?.ok()).toBeTruthy();
  const main=page.getByRole("main");
  await expect(main).toContainText("Susan C. Carter");
  await expect(main).toContainText("Office of the Under Secretary of War");
  await expect(main).toContainText("Cartographer");
  await expect(main.getByRole("region",{name:"Immediate pre-OSS affiliation"})).toContainText("No reviewed claim");
});

test("Box 736 credits the Stallings archive while keeping the exact transfer open", async ({ page }) => {
  expect((await page.goto("./people/1448fa2a-a922-56e4-a160-6a3bc1478b29/"))?.ok()).toBeTruthy();
  const main=page.getByRole("main");
  await expect(main.getByRole("region",{name:"Last civilian employer before service"})).toContainText("Metro-Goldwyn-Mayer");
  await expect(main).toContainText("Fox Movietone News");
  await expect(main).toContainText("Recalled Marine officer");
  await expect(main).toContainText("OSS service certificate");
  await expect(main.getByRole("region",{name:"Immediate pre-OSS affiliation"})).toContainText("No reviewed claim");
});
