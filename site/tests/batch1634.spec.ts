import { expect, test } from "@playwright/test";

test("Taylor's immediate employer and earlier Vassar and Rome roles stay separate", async ({ page }) => {
  await page.goto("people/89e6570c-e0e9-537e-b537-ec1551970c79/");
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  await expect(immediate).toContainText("Bryn Mawr College");
  await expect(immediate).toContainText("dean of the Graduate School");
  await expect(immediate).not.toContainText("Vassar College");
  await expect(earlier).toContainText("Vassar College");
  await expect(earlier).toContainText("American Academy in Rome");
  await expect(earlier).toContainText(/professional affiliation/i);
  await expect(page.getByRole("region", { name: "Evidence and citations" }).locator('a[href*="bmc-1974-05"]')).not.toHaveCount(0);
});

test("Flues's state job and own practice are earlier than his last unnamed law firm", async ({ page }) => {
  await page.goto("people/c550e7cf-96e3-503f-b3e4-e02acdec4de4/");
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  const last = page.getByRole("region", { name: "Last civilian employer before service" });
  const earlier = page.locator("#earlier-affiliations").locator("..");
  await expect(immediate).toContainText("Army Air Forces");
  await expect(last).toContainText("Attorney");
  await expect(last).not.toContainText("Ohio Office of the Attorney General");
  await expect(earlier).toContainText("Ohio Office of the Attorney General");
  await expect(earlier).toContainText("Attorney in own practice");
});

test("Galenson's immediate War Department role is civilian employment", async ({ page }) => {
  await page.goto("people/30a94b28-903c-51f8-8e80-d36f8c7271fb/");
  const immediatelyBefore = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  await expect(immediatelyBefore).toContainText("United States War Department");
  await expect(immediatelyBefore).toContainText("Principal economist");
  await expect(immediatelyBefore).toContainText(/employment/i);
  await expect(page.getByRole("region", { name: "Earlier pre-OSS affiliations" })).toContainText("Hunter College");
});

test("the two Welch filings retain their own routes and neither gains the register employer", async ({ page }) => {
  for (const id of ["01467b07-f41e-5452-863d-8114b52a1184", "3ceb7696-7c1a-5f4c-8ad2-7f7d2f5ee07b"]) {
    await page.goto(`people/${id}/`);
    await expect(page).toHaveURL(new RegExp(`/people/${id}/$`));
    await expect(page.getByRole("heading", { level: 1 })).toContainText("John F Welch");
    await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" }).getByRole("article")).toHaveCount(0);
    await expect(page.getByRole("region", { name: "Last civilian employer before service" }).getByRole("article")).toHaveCount(0);
    await expect(page.locator("main")).not.toContainText("Officer in charge of Grain and Seed");
  }
});
