import { expect, test, type Page } from "@playwright/test";

const previous = (page: Page) => page.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });

test("Study between mission reports is not a college job", async ({ page }) => {
  await page.goto("people/4d3cef56-b393-5eb6-b942-e9096266b213/");
  for (const role of ["Student"]) {
    await expect(previous(page)).toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
  }
  for (const claim of ["A July 1936 mission report places Hettie Lee Ewing at Abilene Christian College as a student."]) {
    await expect(evidence(page)).toContainText(claim);
  }
  await expect(evidence(page).locator('a[href*="www.therestorationmovement.com"]')).not.toHaveCount(0);
});

test("Goldman studied at Columbia and in Paris; neither is counted as employment", async ({ page }) => {
  await page.goto("people/f85b29cc-b319-5e65-9714-aa3500ae1394/");
  for (const role of ["Undergraduate, A.B. with honors","Graduate student","Composition student of Nadia Boulanger"]) {
    await expect(previous(page)).toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
  }
  for (const claim of ["Richard Franko Goldman graduated from Columbia University with honors in 1930.","Goldman spent a year in graduate study at Columbia before going to Paris to study composition.","Richard Franko Goldman studied composition with Nadia Boulanger in Paris after his graduate year at Columbia."]) {
    await expect(evidence(page)).toContainText(claim);
  }
  await expect(evidence(page).locator('a[href*="memboa.operaamerica.org"]')).not.toHaveCount(0);
});

test("University fieldwork keeps Gordon Hewes in a student role", async ({ page }) => {
  await page.goto("people/d2ab6b93-a7ed-50a6-ae71-07c339ef98d0/");
  for (const role of ["Anthropology undergraduate, A.B.","Graduate student, anthropology field survey"]) {
    await expect(previous(page)).toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
  }
  for (const claim of ["Gordon W. Hewes completed his undergraduate anthropology degree at Berkeley in 1938.","As a California graduate student in 1940, Hewes surveyed fishing methods along the Pacific coast and the Klamath River."]) {
    await expect(evidence(page)).toContainText(claim);
  }
  await expect(evidence(page).locator('a[href*="digicoll.lib.berkeley.edu"]')).not.toHaveCount(0);
});

test("The adviser appointment stands apart from the disputed graduate year", async ({ page }) => {
  await page.goto("people/e869ed0f-aeff-58c7-a423-85fc227136bc/");
  for (const role of ["Undergraduate, A.B.","Graduate student, A.M.","Experimental College adviser in English"]) {
    await expect(previous(page)).toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
  }
  for (const claim of ["Columbia records agree that Francis Steegmuller received his bachelor’s degree in 1927.","Columbia’s library journal dates Steegmuller’s master’s degree to 1928. Its collection guide gives 1927.","The University of Wisconsin listed Francis Steegmuller on the Experimental College teaching staff as an adviser in English in 1928."]) {
    await expect(evidence(page)).toContainText(claim);
  }
  await expect(evidence(page).locator('a[href*="asset.library.wisc.edu"]')).not.toHaveCount(0);
  await expect(previous(page).getByText(/medium · qualified lead/i)).toHaveCount(1);
  await expect(evidence(page)).not.toContainText("Francis J. Steegmuller was a documented prewar writer, novelist and biographer; the accessible sources do not identify a named employer.");
});

test("Cooperative teacher training and graduate study are not payroll records", async ({ page }) => {
  await page.goto("people/4aa27c9a-11a7-559e-9125-a0d7aff5b517/");
  for (const role of ["Undergraduate in sociology and practice teaching","Graduate student in sociology"]) {
    await expect(previous(page)).toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
  }
  for (const claim of ["Everett Keith Wilson trained at Antioch College and taught at Pine Mountain through its practice-teaching program.","Wilson left Pine Mountain in 1940 for graduate sociology at the University of Chicago. The school archive lists his master’s thesis in 1942."]) {
    await expect(evidence(page)).toContainText(claim);
  }
  await expect(evidence(page).locator('a[href*="pinemountainsettlement.net"]')).not.toHaveCount(0);
});
