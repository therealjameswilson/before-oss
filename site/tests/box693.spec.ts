import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX693 !== "1" && !sources.includes("u0002_0000024/id/10188"),
  "Box 693 evidence is not in this public snapshot");

const earlier = "Earlier pre-OSS affiliations";
const indexed = "How the person appears in the index";

test("Winston Scott's earlier university job is distinct from the FBI assignment and last civilian employer", async ({ page }) => {
  expect((await page.goto("./people/00b75765-8f91-5477-8477-37e63bfb9cb6/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: earlier })).toContainText("Assistant in Commercial Mathematics");
  await expect(page.getByRole("region", { name: earlier })).toContainText("Graduate study in algebra");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).toContainText("Federal Bureau of Investigation");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("University of Alabama");
  await expect(page.getByRole("region", { name: "Evidence and citations" })).toContainText("March 17, 1941");
  for (const item of ["8623", "10188"]) {
    await expect(page.locator(`a[href$="/u0002_0000024/id/${item}"]`).first()).toBeVisible();
  }
});

test("Scotto is a qualified parish candidate and the literal empty note stays on the right Robert Scott row", async ({ page }) => {
  expect((await page.goto("./people/432d4ea2-8310-5a4c-ae12-3d0b867144b5/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: earlier })).toContainText("Parish vicar (candidate identity)");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("Algiers");
  expect((await page.goto("./people/96b934f9-7e05-534c-97dd-789e43f8b3b9/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: indexed })).toContainText("empty");
  expect((await page.goto("./people/88f28d1a-ff4c-5fd8-a539-f4ea08c7d4a7/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: indexed })).not.toContainText("empty");
});
