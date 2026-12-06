import { expect, test } from "@playwright/test";

const rockne = "598f0234-1f43-5e74-9bbb-81e1ef7513f7";
const rogne = "38bc7d1f-4110-5109-a9aa-a9069025ed11";

test("reviewed Rogne and Rockne alias keeps both filings and no ship-as-employer entry", async ({ page }) => {
  expect((await page.goto(`./people/${rockne}/`))?.ok()).toBeTruthy();
  // This regression also runs on the older tracked public snapshot until
  // the corrected dataset is released. That snapshot still has both profiles.
  test.skip(!(await page.getByRole("heading", { name: "Sverre B Rogne", exact: true }).count())
    && await page.getByRole("heading", { name: "Sverre B Rockne", exact: true }).count() > 0,
  "Review is not yet in this snapshot.");
  await expect(page).toHaveURL(new RegExp(`/before-oss/people/${rogne}/$`));
  await expect(page.getByRole("heading", { name: "Sverre B Rogne", exact: true })).toBeVisible();
  await expect(page.getByText("Merchant seafarer aboard M/S Pleasantville", { exact: true }).first()).toBeVisible();
  await expect(page.getByText("Messboy aboard D/T Liss", { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("region", { name: "Last civilian employer before service" }))
    .not.toContainText("Pleasantville");
});
