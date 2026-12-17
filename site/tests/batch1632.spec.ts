import { expect, test } from "@playwright/test";

test("May's Customs employment and Treasury detail are separate, with no immediate claim", async ({ page }) => {
  await page.goto("people/7f270962-a2f6-5652-ba53-f91fcc9ddcba/");
  const work = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  await expect(work).toContainText("Bureau of Customs");
  await expect(work).toContainText("Chief, Field Investigative Staff (on loan from Bureau of Customs)");
  await expect(work).toContainText("does not establish a new appointment");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" }).getByRole("article")).toHaveCount(0);
});

test("Halderman has a named State job and a separately documented earlier law practice", async ({ page }) => {
  await page.goto("people/053a2007-1902-5cd7-9576-2e0016ef5f6f/");
  const work = page.getByRole("region", { name: "Other documented affiliations and occupations" });
  await expect(work).toContainText("Assistant to the Legal Adviser");
  await expect(work).toContainText("C. W. & J. W. Halderman");
  await expect(work).toContainText("before his documented 1943 Army observation");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" }).getByRole("article")).toHaveCount(0);
});

test("Two unbridged names do not acquire a verified employer", async ({ page }) => {
  for (const id of ["f1b41fee-b483-5aa2-bcc1-8237c625cab3", "03ae20db-07da-5e29-b8f8-647c29a51caa"]) {
    await page.goto(`people/${id}/`);
    await expect(page.getByRole("region", { name: "Last civilian employer before service" }).getByRole("article")).toHaveCount(0);
    await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" }).getByRole("article")).toHaveCount(0);
  }
});
