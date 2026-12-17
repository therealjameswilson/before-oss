import { expect, test } from "@playwright/test";

test("Olson's named civilian employer is an explicitly documented predecessor", async ({ page }) => {
  await page.goto("people/7a560371-c590-560a-824e-45a30c6ec7fb/");
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  await expect(immediate).toContainText("Soil Conservation Service");
  await expect(immediate).toContainText("Head, Erosion History Section");
  await expect(immediate).toContainText("explicitly describes the move");
});

test("Van Arkel and Pratt have documented NLRB work without an asserted direct transfer", async ({ page }) => {
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  for (const [id, role] of [
    ["3e9f09d0-2a84-505f-ae59-60b1ae8dd865", "Associate General Counsel"],
    ["81176968-c401-5cbd-9938-f4bd5a7b8fab", "Chief Trial Examiner"],
  ]) {
    await page.goto(`people/${id}/`);
    await expect(earlier).toContainText("National Labor Relations Board");
    await expect(earlier).toContainText(role);
    await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" }).getByRole("article")).toHaveCount(0);
  }
});

test("An unsigned identity match does not publish the COI finance role as Barnes's", async ({ page }) => {
  await page.goto("people/d3bd8a0b-e6ff-501a-9890-34439cca316d/");
  await expect(page.getByRole("heading", { name: /Cecil W Barnes/ })).toBeVisible();
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" }).getByRole("article")).toHaveCount(0);
  await expect(page.getByRole("region", { name: "Last civilian employer before service" }).getByRole("article")).toHaveCount(0);
});

test("Belin's ambassadorship and uncompensated trusteeship are distinct affiliations", async ({ page }) => {
  await page.goto("people/0aad1075-1c3b-5009-86ff-1977f26a9889/");
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  await expect(earlier).toContainText("U.S. Ambassador to Poland");
  await expect(earlier).toContainText("professional affiliation");
  await expect(page.getByRole("region", { name: "Evidence and citations" })).toContainText("uncompensated board role");
  await expect(earlier).toContainText("Documented by May 1, 1940");
  await expect(earlier).not.toContainText("1941-02-10");
});
