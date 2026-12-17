import { expect, test, type Page } from "@playwright/test";

const earlier = (page: Page) => page.getByRole("region", {
  name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/,
});
const immediate = (page: Page) => page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });

test("Brough’s earlier Friends Ambulance Unit service is separate from the qualified hospital designation", async ({ page }) => {
  await page.goto("people/3ca05b55-e81c-5a42-bbad-26c07be2abc4/");
  await expect(earlier(page)).toContainText("Friends Ambulance Unit");
  await expect(immediate(page)).toContainText(/St\. John's Ambulance Service/);
  await expect(evidence(page)).toContainText("The China Convoy: What was the right thing to do?");
  await expect(evidence(page)).toContainText("neither source establishes a paid hospital job");
  await expect(civilian(page)).not.toContainText("Friends Ambulance Unit");
  await expect(civilian(page)).not.toContainText(/St\. John's Ambulance Service/);
});

test("Avshalonoff’s confirmed factory work has no invented employer or supervisor title", async ({ page }) => {
  await page.goto("people/aa0b9ccb-7967-54a7-83b2-643f5e960eff/");
  await expect(earlier(page)).toContainText("Factory worker");
  await expect(earlier(page)).not.toContainText("Factory supervisor");
  await expect(earlier(page)).toContainText("Reed College");
  await expect(earlier(page)).toContainText("Portland Junior Symphony");
  await expect(evidence(page)).toContainText("Jacob Avshalomov interview with Bruce Duffie");
  await expect(civilian(page)).not.toContainText("Portland Junior Symphony");
});

test("the Baranski trustee record and Andrews alumni-class heading appear as education", async ({ page }) => {
  await page.goto("people/0111384b-dda8-532f-b560-2f065869fc44/");
  await expect(earlier(page)).toContainText("Bachelor of Arts, Liberal Arts and Sciences");
  await expect(evidence(page)).toContainText("Board of Trustees minutes, June 24, 1941");
  await expect(civilian(page)).not.toContainText("University of Illinois");
  await page.goto("people/ced21977-cb09-5555-9c9f-7fd3dea2735c/");
  await expect(earlier(page)).toContainText("May 1943 degree list");
  await expect(evidence(page)).toContainText("Class of 1944");
  await expect(civilian(page)).not.toContainText("Harvard");
});

test("Greenwalt’s Shippensburg degree does not suggest a named school employer", async ({ page }) => {
  await page.goto("people/c3b7ea70-32bc-597d-95e1-fb0746e3bc28/");
  await expect(earlier(page)).toContainText("Shippensburg State Teachers College");
  await expect(evidence(page)).toContainText("taught geography in Lower Providence");
  await expect(civilian(page)).not.toContainText("Shippensburg State Teachers College");
});
