import { expect, test } from "@playwright/test";

test("Robinson's last named civilian appointment and immediate OSS predecessor stay separate", async ({ page }) => {
  await page.goto("people/e909510a-c0a7-53e3-adb2-4e0c29f8a601/");
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  const civilian = page.getByRole("region", { name: "Last civilian employer before service" });
  await expect(immediate).toContainText("Coordinator of Information");
  await expect(immediate).not.toContainText("Teaching assistant in geography");
  await expect(civilian).toContainText("The Ohio State University");
  await expect(civilian).toContainText("Teaching assistant in geography");
  await expect(page.getByText("Freelance cartographer", { exact: true })).toBeVisible();
  await expect(page.getByText("Graduate teaching assistant in geography", { exact: true })).toBeVisible();
});

test("candidate biographies do not become published pre-OSS employers", async ({ page }) => {
  for (const id of [
    "8629a9a7-9411-59e7-b68d-ec35c9d6a1e4",
    "d67d590a-9939-5b81-9d0a-6c4280e2d367",
    "81c669b7-d465-5095-8f27-6e39e5e9868e",
  ]) {
    await page.goto(`people/${id}/`);
    await expect(page.getByRole("heading", { name: "No publishable pre-OSS affiliation is recorded yet" })).toBeVisible();
    const civilian = page.getByRole("region", { name: "Last civilian employer before service" });
    await expect(civilian.getByRole("article")).toHaveCount(0);
  }
});
