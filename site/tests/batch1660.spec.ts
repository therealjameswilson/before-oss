import { expect, test, type Page } from "@playwright/test";

const immediate = (p: Page) => p.getByRole("region", { name: "Immediate pre-OSS affiliation" });
const civilian = (p: Page) => p.getByRole("region", { name: "Last civilian employer before service" });
const earlier = (p: Page) => p.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
const evidence = (p: Page) => p.getByRole("region", { name: "Evidence and citations" });

test("Fleischer's publishing partnership is separate from Harvard employment", async ({ page }) => {
  await page.goto("people/78894c4c-c8f2-5660-97ef-0667f609c322/");
  await expect(earlier(page)).toContainText("Leo Fleischer KG");
  await expect(earlier(page)).toContainText("General partner");
  await expect(earlier(page)).toContainText("Harvard University");
  await expect(immediate(page)).not.toContainText(/Leo Fleischer|Harvard/);
  await expect(evidence(page)).toContainText("Austrian Historical Commission");
});

test("the Harris suffix correction does not resolve the identity", async ({ page }) => {
  await page.goto("people/ea8782a4-dd85-5c2e-bd2f-822d432a3553/");
  const status = page.getByRole("region", { name: "What the evidence currently supports" });
  await expect(status).toContainText("correcting the prior missing-suffix note");
  await expect(status).toContainText("still leave the match ambiguous");
  await expect(immediate(page)).not.toContainText("Government of Iran");
});

test("Hyman has earlier Censorship employment but no inferred transfer", async ({ page }) => {
  await page.goto("people/e954535e-0a97-5525-a7d9-f27c974a94c6/");
  await expect(earlier(page)).toContainText("Office of Censorship");
  await expect(earlier(page)).toContainText("High-school teacher");
  await expect(immediate(page)).not.toContainText("Office of Censorship");
  await expect(evidence(page)).toContainText("Records of the Office of Strategic Services");
});

test("Jacobs's War Production Board transition is distinct from WPA employment", async ({ page }) => {
  await page.goto("people/b8f3fc7c-c1ab-5c35-b4b4-f075da22e52d/");
  await expect(immediate(page)).toContainText("War Production Board");
  await expect(immediate(page)).toContainText("Documented civilian government employment");
  await expect(earlier(page)).toContainText(/Works? (Projects|Progress) Administration/);
  await expect(evidence(page)).toContainText("Obituary: George Robert Jacobs");
});

test("King's volunteer work and schooling are not civilian employers", async ({ page }) => {
  await page.goto("people/850ad767-98d3-5fd1-83c2-2b30e1bc2893/");
  await expect(immediate(page)).toContainText("American Field Service volunteer");
  await expect(earlier(page)).toContainText("Georgetown University");
  await expect(civilian(page)).not.toContainText(/American Field Service|Georgetown/);
  await expect(evidence(page)).toContainText("Private Ventures");
});

test("Noel's dated Guadalajara post has a direct document citation", async ({ page }) => {
  await page.goto("people/6bf61f2f-36bc-58ee-ba26-25e6ca4a1539/");
  await expect(immediate(page)).toContainText("Vice consul, Guadalajara");
  await expect(immediate(page)).toContainText("Documented civilian government employment");
  await expect(evidence(page).getByRole("link", { name: "James A. Noel: employment history" }).first())
    .toHaveAttribute("href", /104-10291-10013\.pdf#page=181$/);
  const facts = page.getByRole("complementary", { name: "Profile facts and archival status" });
  await expect(facts).toContainText("Personnel file indexed");
  await expect(facts).not.toContainText("2022 release");
});

test("Bekker's Kentucky candidate remains a visible conflict, not an established employer", async ({ page }) => {
  await page.goto("people/b66bea87-4bc5-5d87-b198-d2915ca59bd6/");
  await expect(page.getByRole("region", { name: "Evidence conflicts" })).toContainText("University of Kentucky");
  await expect(immediate(page)).not.toContainText("University of Kentucky");
  await expect(civilian(page)).not.toContainText("University of Kentucky");
});
