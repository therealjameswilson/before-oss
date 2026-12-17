import { expect, test, type Page } from "@playwright/test";

const citations = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });
const immediate = (page: Page) => page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const earlier = (page: Page) => page.getByRole("region", {
  name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/,
});

test("Lutkins’s civilian appointment and Army assignment appear under separate questions", async ({ page }) => {
  await page.goto("people/b19c45a2-78b2-5124-af42-c853023858e2/");
  await expect(immediate(page)).toContainText("Army basic trainee");
  await expect(civilian(page)).toContainText("Foreign Service officer and vice consul");
  await expect(civilian(page).getByRole("link", { name: "Documented civilian government employment" })).toBeVisible();
  await expect(citations(page)).toContainText("February 20, 1942");
  await expect(citations(page)).toContainText("March 3, 1942");
  await expect(earlier(page)).toContainText("Ordnance plant work (employer unnamed)");
});

test("Oppenheimer’s retail employment and later OPA job do not collapse into each other", async ({ page }) => {
  await page.goto("people/dcfdf978-f138-5b06-9bbf-805911aaeaf6/");
  await expect(earlier(page)).toContainText("Home-furnishings buyer");
  await expect(citations(page)).toContainText("Businessmen appointed to Price Division’s staff");
  await expect(civilian(page)).toContainText("Office of Price Administration");
  await expect(civilian(page)).not.toContainText("Bloomingdale");
});

test("Hawkins’s paid COI role is evidence-linked and Bayon’s civilian role remains earlier", async ({ page }) => {
  await page.goto("people/37730428-3089-5ca3-b4c6-3d65cac7ddf9/");
  await expect(immediate(page)).toContainText("Code clerk, GS-3");
  const reviewLink = immediate(page).getByRole("link", { name: "Documented civilian government employment" });
  await expect(reviewLink).toHaveAttribute("href", /^#claim-/);
  const target = await reviewLink.getAttribute("href");
  await expect(citations(page).locator(target!)).toHaveCount(1);
  await page.goto("people/21ddc126-8e27-5d71-92d7-70c55d1e9538/");
  await expect(earlier(page)).toContainText("Civilian employee (title not stated)");
  await expect(citations(page)).toContainText("after leaving the U.S. Army in 1919");
  await expect(civilian(page)).not.toContainText("American Graves Registration Service");
});
