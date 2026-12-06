import { expect, test } from "@playwright/test";

const earlier = "Earlier pre-OSS affiliations";
const immediate = "Immediate pre-OSS affiliation";
const civilian = "Last civilian employer before service";
const context = "Other documented affiliations and occupations";

test("Schubel's dated insurer job is separate from Army intake and the last job", async ({ page }) => {
  expect((await page.goto("./people/41c0a1b2-0ad7-5070-a311-1eb8455d1ad9/"))?.ok()).toBeTruthy();
  const insuredRole = page.getByRole("region", { name: context }).getByRole("article").filter({ hasText: "Safety engineer" });
  await expect(insuredRole).toContainText("May 22, 1941");
  await expect(insuredRole).toContainText("documented pre-OSS");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Liberty");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Liberty");
  await expect(page.getByRole("region", { name: context })).toContainText("Army intake");
  await insuredRole.getByRole("link", { name: /Liberty Insurance Company/ }).click();
  await expect(page.getByRole("heading", { level: 1, name: "Liberty Insurance Company (New York)" })).toBeVisible();
});

test("Schriever's earlier Army service is distinct from his immediate schooling", async ({ page }) => {
  expect((await page.goto("./people/200cedcd-ab12-5d44-a352-e76be3ff2cf8/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: earlier })).toContainText("Army service in the Aleutian Islands");
  await expect(page.getByRole("region", { name: immediate })).toContainText("Officer candidate");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText(/University of Missouri|Army/);
});

test("Schryver's studies do not project his publishing employers backward", async ({ page }) => {
  expect((await page.goto("./people/be91d383-3d5f-5a0f-9696-62317b26ca2a/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: earlier })).toContainText("University of Chicago");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText(/Doubleday|Viking|Putnam/);
});

test("a dated reserve entry is not an immediate posting or a named job", async ({ page }) => {
  expect((await page.goto("./people/3ceefe77-877f-580b-9a60-595c0bab373a/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: context })).toContainText("Enlisted Reserve Corps entry");
  await expect(page.getByRole("region", { name: context })).toContainText("General industry clerks");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Enlisted Reserve Corps");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("General industry clerks");
});
