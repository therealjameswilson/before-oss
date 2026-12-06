import { expect, test } from "@playwright/test";

test("Rosenau's dated Army entry is distinct from his later OSS role and earlier schooling", async ({ page }) => {
  expect((await page.goto("./people/27e7f5c2-4c62-5d83-88af-b5e10554bff9/"))?.ok()).toBeTruthy();
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  const army = earlier.getByText("Army draftee (prior unit not identified)", { exact: true });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX659 !== "1" && !(await army.count()), "Box 659 is not in this snapshot.");
  await expect(army).toBeVisible();
  await expect(earlier.getByRole("link", { name: /Lincoln School/ })).toBeVisible();
  await expect(earlier.getByRole("link", { name: "University of Wisconsin" })).toBeVisible();
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("cryptographer");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("University of Wisconsin");
});

test("George Rose's Army occupation category does not create an employer", async ({ page }) => {
  expect((await page.goto("./people/a61359ac-ac23-58b0-8c71-910b88fb46a2/"))?.ok()).toBeTruthy();
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  const label = earlier.getByRole("heading", { name: "Bookkeepers and cashiers, except bank cashiers", exact: true });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX659 !== "1" && !(await label.count()), "Box 659 is not in this snapshot.");
  await expect(label).toBeVisible();
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("Bookkeepers");
});

test("Irwin Rosenberg's identity conflict is citable without publishing an attributed role", async ({ page }) => {
  expect((await page.goto("./people/5fa32809-9057-5c6b-9e33-ff687e907dfb/"))?.ok()).toBeTruthy();
  const conflict = page.getByRole("region", { name: "Evidence conflicts" });
  const note = conflict.getByText(/exact unshared printed field leads to a differently named/);
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX659 !== "1" && !(await note.count()), "Box 659 is not in this snapshot.");
  await expect(note.first()).toBeVisible();
  await expect(conflict.getByRole("link", { name: /Army Serial Number Merged File/ })).toBeVisible();
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("Army");
});
