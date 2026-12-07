import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(!sources.includes("Box 733 protected-field and bounded literal comparisons"), "Box 733 is not in this snapshot");

test("Box 733 separates Spiegel's fellowship and degrees from Duquesne", async ({ page }) => {
  expect((await page.goto("./people/4967f3ba-9acd-51ad-bbd7-c4c90dc5835e/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Study fellowship");
  await expect(page.getByRole("main")).toContainText("Doctorate in law");
  const employer=page.getByRole("region",{name:"Last civilian employer before service"});
  await expect(employer).toContainText("Duquesne University");
  await expect(employer).not.toContainText("Cornell");
});

test("Box 733 displays Spinelli's earlier work and several affiliations without an OSS appointment", async ({ page }) => {
  expect((await page.goto("./people/b11c3a96-c099-5b37-a4a5-9345e08735d4/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("French Foreign Legion");
  await expect(page.getByRole("main")).toContainText("Emergency Rescue Committee");
  await expect(page.getByRole("main")).toContainText("service reported in 1943");
  await expect(page.getByRole("region",{name:"Immediate pre-OSS affiliation"})).toContainText("No reviewed claim");
});

test("Box 733 separates Spingarn's reserve commission from teaching and Signal Corps service", async ({ page }) => {
  expect((await page.goto("./people/75827460-c5df-5427-ae00-ad88babe8aca/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Second lieutenant, Field Artillery Reserve");
  await expect(page.getByRole("region",{name:"Last civilian employer before service"})).toContainText("Trinity College");
  const immediate=page.getByRole("region",{name:"Immediate pre-OSS affiliation"});
  await expect(immediate).toContainText("U.S. Army Signal Corps");
  await expect(immediate).toContainText("strongly date bounded");
});

test("Box 733 retains both Spiropoulos records on the same reserve profile", async ({ page }) => {
  expect((await page.goto("./people/5bb9f08a-0dc5-5b05-bf5c-3501904dd704/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Index row 2");
  await expect(page.getByRole("main")).toContainText("Enlisted reserve record; activation not established");
  await expect(page.getByRole("region",{name:"Last civilian employer before service"})).not.toContainText("Radio operators");
});
