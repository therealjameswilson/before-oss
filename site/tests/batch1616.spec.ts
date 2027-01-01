import { expect, test } from "@playwright/test";

test("Ford's historical studios are distinct from the Naval Reserve", async ({ page }) => {
  await page.goto("people/7d6735a8-041f-5f74-9a6b-d59f868201d8/");
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation", exact: true });
  await expect(immediate).toContainText("Coordinator of Information");
  await expect(immediate).toContainText("Field Photographic Division");
  await expect(page.getByRole("link", { name: "United States Naval Reserve", exact: true }).first()).toBeVisible();
  for (const studio of ["Universal Film Manufacturing Company", "Fox Film Corporation", "Twentieth Century-Fox Film Corporation"]) {
    await expect(page.getByRole("link", { name: studio, exact: true }).first()).toBeVisible();
    await expect(immediate).not.toContainText(studio);
  }
});

test("Nathan's Wharton research is earlier employment, not his OSS transfer", async ({ page }) => {
  await page.goto("people/546d96f6-a6bf-5cf2-b2c7-78c4e28bf06d/");
  await expect(page.getByRole("link", { name: "Wharton School, Industrial Research Department", exact: true }).first()).toBeVisible();
  await expect(page.getByText("Part-time unemployment survey researcher", { exact: true }).first()).toBeVisible();
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation", exact: true });
  await expect(immediate).toContainText("United States Army");
  await expect(immediate).not.toContainText("Wharton");
});

test("Iwamatsu's studies and earlier editorial role are kept distinct", async ({ page }) => {
  await page.goto("people/aa60664e-da42-5dd7-a4d0-d8bbfb43368e/");
  await expect(page.getByRole("link", { name: "Bijutsu shinbun (美術新聞)", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "Art Students League of New York", exact: true }).first()).toBeVisible();
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation", exact: true });
  await expect(immediate).not.toContainText(/Bijutsu shinbun|Art Students League/);
});
