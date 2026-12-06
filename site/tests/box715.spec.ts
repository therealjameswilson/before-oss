import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX715 !== "1" && !sources.includes("89442NCJRS.pdf#page=17"),
  "Box 715 evidence is not in this public snapshot");

test("Box 715 separates Curt Siodmak's Elstree employment from screen credits", async ({ page }) => {
  expect((await page.goto("./people/8af2859d-d0c8-59de-a907-4def24490710/"))?.ok()).toBeTruthy();
  const early = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  await expect(early).toContainText("British International Studios");
  await expect(early).toContainText("Temporary studio position");
  await expect(early).toContainText("Screenwriter, I Walked with a Zombie");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("Universal Pictures");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("British International Studios");
});

test("Box 715 lists Charles Siragusa's civilian agency without assuming a direct OSS transfer", async ({ page }) => {
  expect((await page.goto("./people/b81464c0-424e-55b9-b292-77023f621beb/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).toContainText("Federal Bureau of Narcotics");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("Federal Bureau of Narcotics");
  await expect(page.getByRole("region", { name: "Earlier pre-OSS affiliations" })).toContainText("Immigration and Naturalization");
});

test("Box 715 distinguishes Singlaub's earlier study and commission from the regiment", async ({ page }) => {
  expect((await page.goto("./people/e972f0e6-54f0-5b2e-a07c-035c83718850/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).toContainText("515th Parachute Infantry Regiment");
  const early = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  await expect(early).toContainText("Student and Army ROTC participant");
  await expect(early).toContainText("Infantry second lieutenant, U.S. Army Reserve");
});
