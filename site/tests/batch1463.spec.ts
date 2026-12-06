import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(!sources.includes("Bounded Box 727 field and literal comparisons"), "Box 727 is not in this snapshot");

test("Box 727 shows Sobecki's two early Polish Army appointments without inferring a transfer", async ({ page }) => {
  expect((await page.goto("./people/64973a5c-cdd2-5fb4-bb7c-2580a953bcbb/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Second lieutenant, 78th Infantry Regiment");
  await expect(page.getByRole("main")).toContainText("Captain in a communications command assignment");
  await expect(page.getByRole("region",{ name: "Immediate pre-OSS affiliation" })).not.toContainText("78th");
});

test("Box 727 keeps corroborated identity and the absence of an earlier role separate", async ({ page }) => {
  expect((await page.goto("./people/5cee0934-c05e-52df-afa4-1a7b4462b635/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("A scholarly roster");
  await expect(page.getByRole("region",{ name: "Last civilian employer before service" })).not.toContainText("Project Eagle");
  expect((await page.goto("./people/98a5e40a-df4f-52fb-a468-123d29002ab1/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region",{ name: "Evidence conflicts" })).toContainText("given-name spelling");
  await expect(page.getByRole("main")).not.toContainText("Attendants, recreation and amusement");
});

test("Box 727 keeps Snower's schooling and Snyder's training separate from employers", async ({ page }) => {
  expect((await page.goto("./people/84ea25db-f77e-55db-ad7d-b373fe898f2c/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Phillips Academy");
  await expect(page.getByRole("main")).toContainText("Harvard College");
  await expect(page.getByRole("region",{ name: "Last civilian employer before service" })).not.toContainText("Phillips Academy");
  expect((await page.goto("./people/c688e6ed-7a90-5040-b025-a560d83f814a/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region",{ name: "Immediate pre-OSS affiliation" })).toContainText(/probable/i);
  await expect(page.getByRole("main")).not.toContainText("hospitalization");
});
