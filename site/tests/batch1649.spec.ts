import { expect, test, type Page } from "@playwright/test";

const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });
const lastCivilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const earlier = (page: Page) => page.getByRole("region", {
  name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/,
});

test("Howell’s cited State appointment is separate from the reported newspapers", async ({ page }) => {
  await page.goto("people/8e53fe72-a16b-5304-8603-18e73fe7a3d9/");
  await expect(lastCivilian(page)).toContainText("United States Department of State");
  await expect(lastCivilian(page)).toContainText("Documented civilian government employment");
  await expect(lastCivilian(page)).not.toContainText("Plain Dealer");
  await expect(earlier(page).getByRole("article").filter({ hasText: "Cleveland Plain Dealer" })).toContainText("medium");
  await expect(evidence(page)).toContainText("April 6, 1942");
});

test("Reece’s civil service is named without backdating OSS or declaring an immediate transfer", async ({ page }) => {
  await page.goto("people/b661b510-a4d9-574a-951f-78acb16780f5/");
  await expect(earlier(page)).toContainText("Department of the Interior");
  await expect(earlier(page)).toContainText("Department of State");
  await expect(evidence(page)).toContainText("the precise predecessor-agency and effective dates are not established", { ignoreCase: true });
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("Department of State");
});

test("King’s linked papers corroborate identity without calling his consular posting a civilian job", async ({ page }) => {
  await page.goto("people/a345b451-2fe0-533c-9a49-5f24754e542a/");
  await expect(evidence(page)).toContainText("Register of the David Wooster King Papers");
  await expect(earlier(page)).toContainText("Vice consul at Casablanca");
  await expect(earlier(page)).not.toContainText("Documented civilian government employment");
  await expect(lastCivilian(page)).not.toContainText("Department of State");
});
