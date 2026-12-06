import { expect, test } from "@playwright/test";

const staged = process.env.BEFORE_OSS_EXPECT_BOX672 === "1";
const earlier = "Earlier pre-OSS affiliations";
const other = "Other documented affiliations and occupations";
const immediate = "Immediate pre-OSS affiliation";
const civilian = "Last civilian employer before service";

test("Sakai's two earlier publications are distinct from Asahi and the Navy", async ({ page }) => {
  expect((await page.goto("./people/79b5836f-bf08-5015-98d3-98c2ee288398/"))?.ok()).toBeTruthy();
  const previous = page.getByRole("region", { name: earlier });
  const rafu = previous.getByRole("link", { name: "Rafu Shimpo", exact: true });
  test.skip(!staged && !(await rafu.count()), "Box 672 is not in this snapshot.");
  await expect(rafu).toBeVisible();
  await expect(previous).toContainText("International Graphic Magazine");
  const last = page.getByRole("region", { name: civilian });
  await expect(last).toContainText("Asahi");
  await expect(last).not.toContainText("Through 1942-12");
  await expect(page.getByRole("region", { name: immediate })).toContainText("Boulder");
  await expect(page.getByRole("region", { name: immediate })).toContainText("overlap require review");
});

test("Sahl's journalism and Marseille refugee work are not coded as payroll", async ({ page }) => {
  expect((await page.goto("./people/0b6793e3-9953-5fa5-aea7-613fe91b23ec/"))?.ok()).toBeTruthy();
  const previous = page.getByRole("region", { name: earlier });
  const centre = previous.getByRole("link", { name: "Centre Américain de Secours", exact: true });
  test.skip(!staged && !(await centre.count()), "Box 672 is not in this snapshot.");
  await expect(centre).toBeVisible();
  await expect(previous).toContainText("Das Tage-Buch");
  await expect(previous).toContainText("Refugee-aid interviewer");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText(/Tage-Buch|Centre Américain/);
});

test("Sain's residual job category does not put him in the oil-company directory", async ({ page }) => {
  expect((await page.goto("./people/0c1240a9-e6b5-5b5a-9c09-91119165a82d/"))?.ok()).toBeTruthy();
  const documented = page.getByRole("region", { name: other });
  test.skip(!staged && !(await documented.count()), "Box 672 is not in this snapshot.");
  await expect(documented).toContainText("Filling-station and parking-lot attendants category");
  await expect(documented.getByRole("link", { name: "United States Army", exact: true })).toHaveCount(1);
  expect((await page.goto("./oil-companies/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("link", { name: "James W Sain", exact: true })).toHaveCount(0);
  await expect(page.getByRole("link", { name: "George C Sakellaris", exact: true })).toBeVisible();
});

test("Salamacha's shared service field remains an evidence conflict", async ({ page }) => {
  expect((await page.goto("./people/7978cc45-fcda-54cd-88ec-21b7fb35dc6c/"))?.ok()).toBeTruthy();
  const conflict = page.getByRole("region", { name: "Evidence conflicts" });
  test.skip(!staged && !(await conflict.count()), "Box 672 is not in this snapshot.");
  await expect(conflict).toContainText("Box 762");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Army intake");
});
