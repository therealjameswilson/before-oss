import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(!sources.includes("Box 731 protected-field and bounded literal comparisons"), "Box 731 is not in this snapshot");

test("Box 731 distinguishes Speiser's grant, promotions and qualified predecessor", async ({ page }) => {
  expect((await page.goto("./people/6683b0d3-8282-56ee-902d-9308d3059cea/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Guggenheim Fellowship");
  await expect(page.getByRole("main")).toContainText("Assistant professor of Semitics");
  const civilian = page.getByRole("region",{ name:"Last civilian employer before service" });
  await expect(civilian).toContainText("Professor of Semitics");
  await expect(civilian).toContainText("1931");
  await expect(civilian).not.toContainText("Guggenheim");
  await expect(page.getByRole("region",{ name:"Immediate pre-OSS affiliation" })).toContainText(/probable/i);
});

test("Box 731 shows Spaur's reported distillery work without naming a college or last workplace", async ({ page }) => {
  expect((await page.goto("./people/25346b3c-dd04-544c-bea7-cda89f52d61a/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Green River Distillery");
  await expect(page.getByRole("main")).toContainText("Student; institution not recorded");
  await expect(page.getByRole("main")).toContainText("qualified lead");
  await expect(page.getByRole("region",{ name:"Last civilian employer before service" })).not.toContainText("Green River");
});

test("Box 731 preserves both separately indexed Spauldling profile routes", async ({ page }) => {
  for (const id of ["f5365a53-ed78-5ed9-909e-19fe93cb0e90","861d95a1-53b8-54e4-baa8-2d8e6fd7387e"]) {
    expect((await page.goto(`./people/${id}/`))?.ok()).toBeTruthy();
    await expect(page.getByRole("heading",{name:"John P Spauldling",level:1})).toBeVisible();
  }
  await expect(page.getByRole("main")).toContainText("adjacent lieutenant");
});
