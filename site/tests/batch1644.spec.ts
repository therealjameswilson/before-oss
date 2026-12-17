import { expect, test, type Page } from "@playwright/test";

const earlier = (page: Page) => page.getByRole("region", {
  name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/,
});
const immediate = (page: Page) => page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const citations = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });

test("Coyer’s documented school employment and Buffalo graduate work are separate", async ({ page }) => {
  await page.goto("people/59ebafd3-8d0e-521d-9815-190f9aa7b109/");
  await expect(earlier(page)).toContainText("Health education teacher and soccer coach");
  await expect(earlier(page)).toContainText("University of Buffalo");
  await expect(citations(page)).toContainText("The Polaris, 1930");
  await expect(civilian(page)).not.toContainText("John Marshall");
  await expect(immediate(page)).not.toContainText("John Marshall");
});

test("Bangsboll’s qualified ship work does not enter the oil-employer directory", async ({ page }) => {
  await page.goto("people/a0a56884-8b58-58fd-b9b6-9511c915cdad/");
  await expect(earlier(page)).toContainText("East Asiatic Company");
  await expect(earlier(page)).toContainText("Panama Transport Company");
  await expect(citations(page)).toContainText("the shipowner has not been established as the contractual employer");
  await expect(civilian(page)).not.toContainText("Panama Transport");
  await expect(immediate(page)).not.toContainText("Panama Transport");
  await page.goto("oil-companies/");
  await expect(page.getByRole("heading", { name: /Leif Bangsboll/ })).toHaveCount(0);
});

test("Auerbach’s Chicago high school appears as education, not a civilian employer", async ({ page }) => {
  await page.goto("people/fcf3aabf-d3dd-52e8-b8aa-a918bae73451/");
  await expect(earlier(page)).toContainText("Sullivan High School");
  await expect(earlier(page)).toContainText("High school student");
  await expect(civilian(page)).not.toContainText("Sullivan High School");
});

test("Bell’s documented postwar family-press work is not presented as prewar employment", async ({ page }) => {
  await page.goto("people/7560afcb-5e35-50c2-812a-2270e4d83998/");
  await expect(earlier(page)).toContainText("Davidson College");
  await expect(earlier(page)).not.toContainText("Ovid Bell Press");
  await expect(civilian(page)).not.toContainText("Ovid Bell Press");
});
