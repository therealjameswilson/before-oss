import { expect, test, type Page } from "@playwright/test";

const previous = (page: Page) => page.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });

test("Factory supervision without a company name", async ({ page }) => {
  await page.goto("people/aa0b9ccb-7967-54a7-83b2-643f5e960eff/");
  for (const role of ["Music assistant to his father","Volunteer; formation not named","Composition pupil of Ernst Toch"]) {
    await expect(previous(page)).toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
  }
  for (const finding of ["Martin Bookspan calls Jacob Avshalomov a factory supervisor and lists Tientsin, Shanghai and Peiping. He does not name a company.","Jacob Avshalomov helped prepare scores and individual instrumental parts for his father’s music in his spare time.","Jacob Avshalomov joined a British volunteer corps in China in 1937 before he left for the United States.","Jacob Avshalomov studied with composer Ernst Toch in Los Angeles before moving to Portland."]) {
    await expect(evidence(page)).toContainText(finding);
  }
  await expect(evidence(page).locator('a[href*="nwr-site-liner-notes.s3.amazonaws.com"]')).not.toHaveCount(0);
});

test("College, fellowship and graduate degree have separate dates", async ({ page }) => {
  await page.goto("people/d8754b27-3c32-5445-a5fe-063299aa869c/");
  for (const role of ["Undergraduate, A.B.","Henry Prize Fellow","Graduate student, M.A."]) {
    await expect(previous(page)).toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
  }
  for (const finding of ["Ray S. Cline received an A.B. from Harvard University in 1939.","Ray S. Cline held a Henry Prize fellowship at Balliol College, Oxford, in 1939–40.","Ray S. Cline earned his Harvard M.A. in 1941. His junior fellowship began that year."]) {
    await expect(evidence(page)).toContainText(finding);
  }
  await expect(evidence(page).locator('a[href*="tile.loc.gov"]')).not.toHaveCount(0);
});

test("Ticket sales do not establish a named employer", async ({ page }) => {
  await page.goto("people/615b2084-4118-5285-a1f7-aa172f8ada71/");
  for (const role of ["After-school ticket seller","Undergraduate, history and languages","Summer student in Arabic and Turkish","ROTC participant"]) {
    await expect(previous(page)).toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
  }
  for (const finding of ["Richard Nelson Frye sold tickets after school at a family-run movie theater in Danville, Illinois.","Richard Nelson Frye began at the University of Illinois in 1935 and finished his B.A. in 1939.","In the summer of 1938, Richard Nelson Frye studied Arabic and Turkish at Princeton University.","Richard Nelson Frye took part in the Reserve Officers’ Training Corps as an Illinois undergraduate."]) {
    await expect(evidence(page)).toContainText(finding);
  }
  await expect(evidence(page).locator('a[href*="officeofthesecretary.fas.harvard.edu"]')).not.toHaveCount(0);
});

test("The philology doctorate remains qualified", async ({ page }) => {
  await page.goto("people/57b8cf30-0550-55a1-a63e-0b0494066ee6/");
  for (const role of ["Philology student; doctorate"]) {
    await expect(previous(page)).toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
  }
  for (const finding of ["Annemarie Bettmann studied philology in Heidelberg and earned a doctorate. The Chicago account identifies her specialty as classical philology."]) {
    await expect(evidence(page)).toContainText(finding);
  }
  await expect(evidence(page).locator('a[href*="stolpersteine-heidelberg.de"]')).not.toHaveCount(0);
  await expect(previous(page).getByText(/medium · qualified lead/i)).not.toHaveCount(0);
});

test("The dissertation establishes study, not employment", async ({ page }) => {
  await page.goto("people/95326b47-6591-5095-a99e-64b596647fe3/");
  for (const role of ["Doctoral researcher in Latin language and literature"]) {
    await expect(previous(page)).toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
  }
  for (const finding of ["Adele Kibre submitted doctoral work in Latin at the University of Chicago. Her subject was an early medieval commentary on the grammarian Donatus."]) {
    await expect(evidence(page)).toContainText(finding);
  }
  await expect(evidence(page).locator('a[href*="storage.lib.uchicago.edu"]')).not.toHaveCount(0);
});

test("Relief, officer education and overlapping commands stay distinct", async ({ page }) => {
  await page.goto("people/adbb1da1-14ea-5d70-9445-9b429be33320/");
  for (const role of ["Cadet","Student officer","Director","Director-General for Japanese earthquake relief","Commanding general"]) {
    await expect(previous(page)).toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
  }
  for (const finding of ["Frank Ross McCoy entered the U.S. Military Academy in 1893 and graduated in June 1897.","Frank Ross McCoy attended the Army War College in Washington as a serving officer from November 1907 to November 1908.","Frank Ross McCoy directed the Army Transport Service at Tours, France, between November 1918 and January 1, 1919.","Frank Ross McCoy directed American Red Cross earthquake relief in Japan from September to November 1923.","Frank Ross McCoy commanded the Second Corps Area at Governors Island until retiring from the regular Army in October 1938.","Frank Ross McCoy commanded First Army in 1938 while still commanding the Second Corps Area."]) {
    await expect(evidence(page)).toContainText(finding);
  }
  await expect(evidence(page).locator('a[href*="history.state.gov"]')).not.toHaveCount(0);
});

test("Commissioned research is not a salaried ministry appointment", async ({ page }) => {
  await page.goto("people/ed6b9c1a-d6d1-50c5-9246-fd48d2684c88/");
  for (const role of ["Secondary school pupil","Graduate in economics and commerce","Graduate in law","Researcher on a ministry commission","Technical contributor and officeholder"]) {
    await expect(previous(page)).toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
  }
  for (const finding of ["Fausto Romano Pitigliani attended the Liceo Classico \"Ennio Quirino Visconti\" in Rome and finished school a year early.","Fausto Romano Pitigliani earned a degree in economics and commerce in 1924.","Fausto Romano Pitigliani earned a law degree in 1926.","After Fausto Romano Pitigliani returned to Italy in late 1930, the Ministry of Corporations commissioned his research on the corporative system.","In July 1936, Fausto Romano Pitigliani described technical writing for a merchants’ confederation and reported that he held offices there."]) {
    await expect(evidence(page)).toContainText(finding);
  }
  await expect(evidence(page).locator('a[href*="1938-sapienza-leggirazziali.it"]')).not.toHaveCount(0);
});

test("Princeton degrees are separate from the excavation work", async ({ page }) => {
  await page.goto("people/3875835c-ef00-57d8-8ffd-dd1e7eed5857/");
  for (const role of ["Undergraduate, B.A.","Graduate student, Ph.D."]) {
    await expect(previous(page)).toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
  }
  for (const finding of ["Rodney Stuart Young earned a Princeton bachelor’s degree in 1929. That same year he went to Athens as a student.","The American School dates Rodney Stuart Young’s Princeton Ph.D. to 1940, during the years he worked at the Agora."]) {
    await expect(evidence(page)).toContainText(finding);
  }
  await expect(evidence(page).locator('a[href*="www.ascsa.edu.gr"]')).not.toHaveCount(0);
});
