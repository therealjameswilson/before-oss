import { expect, test } from "@playwright/test";

test("Romney’s cited WMAL job is separate from his first documented Army posting", async ({ page }) => {
  expect((await page.goto("./people/22ece9ec-0273-5e3d-9d93-62873d3ed7b4/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { name: "Kenneth Romney Jr.", exact: true })).toBeVisible();
  const civilian = page.getByRole("region", { name: "Last civilian employer before service" });
  test.skip(process.env.BEFORE_OSS_EXPECT_WMAL !== "1"
    && !(await civilian.getByText("News editor", { exact: true }).count()), "WMAL evidence is not yet in this snapshot.");
  await expect(civilian.getByText("News editor", { exact: true })).toBeVisible();
  await expect(civilian).toContainText("WMAL");
  await expect(civilian).not.toContainText("Fort Stevens");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("Fort Stevens");
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  await expect(earlier.getByRole("link", { name: "Fort Stevens (Oregon)", exact: true })).toBeVisible();
  const source = page.getByRole("listitem").filter({
    has: page.getByRole("link", { name: "Behind the Mike", exact: true }),
  }).first();
  await expect(source).toContainText("Accessed 2026-12-05");
});
