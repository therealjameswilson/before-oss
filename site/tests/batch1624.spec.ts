import { expect, test } from "@playwright/test";

test("John Reith's Library job is displayed before military service, not as an OSS transfer", async ({ page }) => {
  await page.goto("people/958f1e49-04cd-57ee-a5ad-8c4a2435f218/");
  const lastCivilian = page.getByRole("region", { name: "Last civilian employer before service" });
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  await expect(lastCivilian).toContainText("Library of Congress");
  await expect(immediate).not.toContainText("Library of Congress");
});

test("David Loa's graduate study is distinct from the Sun Yat-sen University job", async ({ page }) => {
  await page.goto("people/f50f98e6-3420-5d69-a74f-9c76d3038d11/");
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  await expect(immediate).toContainText("Clark University");
  await expect(immediate).not.toContainText("Sun Yat-sen University");
  await expect(page.getByText("Geography assistant", { exact: true })).toBeVisible();
  await expect(page.getByText("National Sun Yat-sen University (Guangzhou)", { exact: true })).toBeVisible();
});
