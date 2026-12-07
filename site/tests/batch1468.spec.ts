import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(!sources.includes("Box 732 protected-field and bounded literal comparisons"), "Box 732 is not in this snapshot");

test("Box 732 separates Speraber's practice and military assignments from NANA", async ({ page }) => {
  expect((await page.goto("./people/c0d3ce41-37b3-5f38-a560-6f0cfd7e1658/"))?.ok()).toBeTruthy();
  const main = page.getByRole("main");
  await expect(main).toContainText("1914-08");
  await expect(main).toContainText("1918-07");
  await expect(main).toContainText("Resumed own civilian medical practice");
  await expect(page.getByRole("region",{ name:"Last civilian employer before service" })).toContainText("Self-employed medical practice");
  await expect(page.getByRole("region",{ name:"Immediate pre-OSS affiliation" })).toContainText("No reviewed claim");
});

test("Box 732 separates Sperling's Troy fieldwork and Yale teaching from inferred dates", async ({ page }) => {
  expect((await page.goto("./people/7836eecd-c4d8-5d41-b89c-6335b0180b0a/"))?.ok()).toBeTruthy();
  const main = page.getByRole("main");
  await expect(main).toContainText("Troy excavation project");
  await expect(main).toContainText("Managing Committee member");
  await expect(page.getByRole("region",{ name:"Immediate pre-OSS affiliation" })).toContainText(/probable/i);
  const employer=page.getByRole("region",{ name:"Last civilian employer before service" });
  await expect(employer).toContainText("Yale University");
  await expect(employer).not.toContainText("1942-04");
});

test("Box 732 does not attach the gallery history to either Harry G Sperling", async ({ page }) => {
  for (const id of ["cfb993f1-85e2-5a55-bd98-57d8fcf9defc","0d333e9e-e785-5e69-94af-8f0c4b72cb3b"]) {
    expect((await page.goto(`./people/${id}/`))?.ok()).toBeTruthy();
    await expect(page.getByRole("heading",{name:"Harry G Sperling",level:1})).toBeVisible();
    await expect(page.getByRole("main").getByRole("link",{name:"F. Kleinberger Galleries"})).toHaveCount(0);
  }
});
