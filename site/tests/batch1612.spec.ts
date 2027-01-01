import { expect, test } from "@playwright/test";

const bratina = "people/da7ee6d6-4395-50df-8ad3-0926edd4002e/";
const desich = "people/fc7008c4-a612-55de-bbf2-b16d109002ad/";
const stevens = "people/2d365fc2-da2c-53fe-b2f5-b9dc98986790/";
const post = "people/dbb41055-5548-5c53-a353-358d9149fd76/";

test("banking work remains visible but is not the direct OSS predecessor", async ({ page }) => {
  await page.goto(bratina);
  await expect(page.getByRole("heading", { name: "Ily Bratina", exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "International Institute of Banking" }).first()).toBeVisible();
  await expect(page.getByText("Coast Artillery Corps second lieutenant", { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation", exact: true }))
    .not.toContainText("International Institute of Banking");
});

test("the State Department detail is displayed separately from employment", async ({ page }) => {
  await page.goto(stevens);
  await expect(page.getByRole("heading", { name: "Anthony Stevens", exact: true })).toBeVisible();
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation", exact: true }))
    .toContainText("Detailed from the State Department");
  await expect(page.getByText("Foreign Service clerk", { exact: true }).first()).toBeVisible();
});

test("the published coaching title and qualified newspaper evidence stay bounded", async ({ page }) => {
  await page.goto(desich);
  await expect(page.getByRole("heading", { name: "Daniel B Desich", exact: true })).toBeVisible();
  await expect(page.getByText("Coach", { exact: true }).first()).toBeVisible();
  await expect(page.getByText("Football coach", { exact: true })).toHaveCount(0);
  await page.goto(post);
  await expect(page.getByRole("heading", { name: "Larry Post", exact: true })).toBeVisible();
  await expect(page.getByText(/sources differ on Boston versus New York/i).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "Liria", exact: true })).toHaveCount(0);
});
