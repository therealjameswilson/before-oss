import { readPeopleSnapshotText } from "./people-fixture";
import { expect, test } from "@playwright/test";

test.skip(!readPeopleSnapshotText().includes("Temporary Army war-bond duty"), "Box 734 is not in this snapshot");

test("Box 734 lists Sporborg's British Ministry and SOE roles without a US OSS appointment", async ({ page }) => {
  expect((await page.goto("./people/38e803b7-7115-5fcc-a55c-7e49d04dfb43/"))?.ok()).toBeTruthy();
  const main=page.getByRole("main");
  await expect(main).toContainText("Ministry of Economic Warfare");
  await expect(main).toContainText("Special Operations Executive");
  await expect(main.getByRole("region",{name:"Immediate pre-OSS affiliation"})).toContainText("No reviewed claim");
  await expect(main.getByRole("region",{name:"Last civilian employer before service"})).toContainText("Slaughter and May");
});

test("Box 734 separates Springer's fisheries from a dated OSS entry", async ({ page }) => {
  expect((await page.goto("./people/2073d664-3994-5e55-8146-4b004808533b/"))?.ok()).toBeTruthy();
  const main=page.getByRole("main");
  await expect(main).toContainText("Indianapolis Activated Sludge Plant");
  await expect(main).toContainText("Florida Marine Products");
  await expect(main).toContainText("Shark Industries");
  await expect(main.getByRole("region",{name:"Immediate pre-OSS affiliation"})).toContainText("No reviewed claim");
});

test("Box 734 distinguishes Springsteen's college, Army finance and last civilian employer", async ({ page }) => {
  expect((await page.goto("./people/8fcf8ba3-38ce-5b0f-a5bf-ebf8d7cb6819/"))?.ok()).toBeTruthy();
  const main=page.getByRole("main");
  await expect(main).toContainText("Temporary Army war-bond duty");
  await expect(main).toContainText("Valparaiso University");
  await expect(main.getByRole("region",{name:"Immediate pre-OSS affiliation"})).toContainText("advanced fiscal instruction");
  const last=main.getByRole("region",{name:"Last civilian employer before service"});
  await expect(last).toContainText("McGill Manufacturing Company");
  await expect(last).not.toContainText("Valparaiso University");
});
