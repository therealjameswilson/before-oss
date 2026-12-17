import { expect, test, type Page } from "@playwright/test";

const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });
const lastCivilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const earlier = (page: Page) => page.getByRole("region", {
  name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/,
});

test("Bagby's State appointment predates military furlough and is not an OSS transfer", async ({ page }) => {
  await page.goto("people/2c346890-fb26-5a92-b5a4-b251881e3e94/");
  await expect(lastCivilian(page)).toContainText("Career Foreign Service officer");
  await expect(lastCivilian(page)).toContainText("Documented civilian government employment");
  await expect(earlier(page)).toContainText("Newspaper advertising work (newspaper unnamed)");
  await expect(evidence(page)).toContainText("March 20, 1941");
  await expect(evidence(page)).toContainText("Neither the furlough date nor the immediate pre-OSS affiliation is established");
  await expect(evidence(page).getByRole("link", { name: /register of the department of state/i }).first()).toHaveAttribute("href", /\/page\/92\//);
});

test("Rossow's clerkship and Vancouver appointment are independently cited, not his final post", async ({ page }) => {
  await page.goto("people/7547fdbd-1721-5d9f-a455-5b21553e33dc/");
  await expect(earlier(page)).toContainText("Foreign Service clerk");
  await expect(earlier(page)).toContainText("vice consul at Vancouver");
  await expect(earlier(page)).toContainText("Documented civilian government employment");
  await expect(evidence(page)).toContainText("July 12, 1940");
  await expect(lastCivilian(page)).not.toContainText("Vancouver");
});

test("Coulehan's wartime roll does not establish his last civilian employment", async ({ page }) => {
  await page.goto("people/561f2a6f-290c-5d27-9d44-69675b61875f/");
  await expect(evidence(page)).toContainText("does not give the title or dates of his Foreign Service work");
  await expect(lastCivilian(page)).not.toContainText("Foreign Service");
});
