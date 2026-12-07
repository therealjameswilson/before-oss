import { expect, test } from "@playwright/test";
import { readPeopleSnapshotText } from "./people-fixture";

test.skip(!readPeopleSnapshotText().includes("Prisoner of war in U.S. custody"),
  "Box 737 is not in this snapshot");

test("Box 737 keeps Stante's captivity distinct from military duty and civilian work", async ({ page }) => {
  expect((await page.goto("./people/306b7120-8734-5789-ab8a-0190a97d996f/"))?.ok()).toBeTruthy();
  const main = page.getByRole("main");
  await expect(main).toContainText("Prisoner of war in U.S. custody");
  await expect(main).toContainText("German Army");
  await expect(main.getByRole("region", { name: "Immediate pre-OSS affiliation" })).toContainText("No reviewed claim");
  await expect(main.getByRole("region", { name: "Last civilian employer before service" })).toContainText("No reliable pre-OSS employer");
});

test("Box 737 serves two separate Edward L Stanton profiles", async ({ page }) => {
  const addresses = ["5c2cf8d6-61f8-5e31-ac69-c2c920da345d", "730072c0-79db-58e3-af00-a5ae7c9b58d6"];
  for (const id of addresses) {
    expect((await page.goto(`./people/${id}/`))?.ok()).toBeTruthy();
    await expect(page).toHaveURL(new RegExp(`/people/${id}/$`));
    await expect(page.getByRole("heading", { name: "Edward L Stanton", level: 1 })).toBeVisible();
    await expect(page.getByRole("region", { name: "Last civilian employer before service" })).toContainText("No reliable pre-OSS employer");
  }
});

test("Box 737 does not publish a CBS employer for the ambiguous Frank Stanton filing", async ({ page }) => {
  expect((await page.goto("./people/a2dd3c55-6e9d-54df-a00b-62374e5442c6/"))?.ok()).toBeTruthy();
  const main = page.getByRole("main");
  await expect(main.getByRole("region", { name: "Last civilian employer before service" })).toContainText("No reliable pre-OSS employer");
  await expect(main.getByRole("region", { name: "Immediate pre-OSS affiliation" })).toContainText("No reviewed claim");
  await expect(main.getByText(/Frank Stanton Papers|World Radio History/)).toHaveCount(0);
});
