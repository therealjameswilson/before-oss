import { expect, test, type Page } from "@playwright/test";

const previous = (page: Page) => page.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });

test("Scholarship and contested pro contract", async ({ page }) => {
  await page.goto("people/697f0736-ba27-55b6-ae7a-6550dd87aa3c/");
  for (const title of ["Student on a football scholarship","Brief football engagement; contract unverified"]) {
    await expect(previous(page)).toContainText(title);
    await expect(civilian(page)).not.toContainText(title);
  }
  for (const statement of ["Michael Burke attended Kingswood School on a football scholarship before going to Penn.","Burke participated in a Philadelphia Eagles scrimmage after college. Accounts differ on how far his professional commitment went."]) {
    await expect(evidence(page)).toContainText(statement);
  }
  await expect(evidence(page).locator('a[href*="sabr.org"]')).not.toHaveCount(0);
  await expect(previous(page).getByText(/medium · qualified lead/i)).toHaveCount(1);
});

test("Tournament duties and vacation coverage stay off the payroll count", async ({ page }) => {
  await page.goto("people/97b90b5c-774c-5d9c-8e52-ca3a4aaeaeec/");
  for (const title of ["Table tennis tournament organizer","Elected convention delegate","Named substitute for the director","Participant in early American training for irregular warfare"]) {
    await expect(previous(page)).toContainText(title);
    await expect(civilian(page)).not.toContainText(title);
  }
  for (const statement of ["Milton Felsen outlined plans for the Iowa City Recreational Center’s table tennis tournament in October 1936.","The University of Iowa branch of the American Student Union elected Milton Felsen to represent it at a Chicago convention in December 1936.","The Iowa City Recreational Center named Milton Felsen to stand in for its director during the December 1936 vacation period.","Milton Felsen took part in the early American guerrilla training program under William Donovan before the OSS was established."]) {
    await expect(evidence(page)).toContainText(statement);
  }
  await expect(evidence(page).locator('a[href*="dailyiowan.lib.uiowa.edu"]')).not.toHaveCount(0);
});

test("Production credit precedes the 1939 film; neither film identifies a paymaster", async ({ page }) => {
  await page.goto("people/140c336b-3df1-5159-b80b-492ec4a0be99/");
  for (const title of ["Cinematographer, Beyond the Rocks"]) {
    await expect(previous(page)).toContainText(title);
    await expect(civilian(page)).not.toContainText(title);
  }
  for (const statement of ["Alfred Gilks photographed Sam Wood’s Beyond the Rocks, a Famous Players-Lasky production released in 1922."]) {
    await expect(evidence(page)).toContainText(statement);
  }
  await expect(evidence(page).locator('a[href*="upload.wikimedia.org"]')).not.toHaveCount(0);
});

test("British recruitment and proposed operation are both qualified", async ({ page }) => {
  await page.goto("people/4b1fbe1c-9f20-51e5-ae9f-0ef466d3c5b8/");
  for (const title of ["Recruit for a proposed operation in Spain","Veteran adviser on the proposed American training program"]) {
    await expect(previous(page)).toContainText(title);
    await expect(civilian(page)).not.toContainText(title);
  }
  for (const statement of ["Jorge Marco identifies Irving Goff as a British Special Operations Executive recruit for a proposed mission to Spain via Gibraltar. The plan changed before departure.","Irving Goff was among the veterans Donovan brought into the American program to help plan guerrilla training after the British proposal changed."]) {
    await expect(evidence(page)).toContainText(statement);
  }
  await expect(evidence(page).locator('a[href*="purehost.bath.ac.uk"]')).not.toHaveCount(0);
  await expect(previous(page).getByText(/medium · qualified lead/i)).toHaveCount(2);
});

test("Acting lessons and broadcast do not identify a network employer", async ({ page }) => {
  await page.goto("people/07d68c4c-f757-5f8c-877e-456b26b4aa00/");
  for (const title of ["University student","Acting pupil of Ilka Grüning","Radio actor"]) {
    await expect(previous(page)).toContainText(title);
    await expect(civilian(page)).not.toContainText(title);
  }
  for (const statement of ["Stefan Schnabel attended the University of Bonn before training as an actor in Germany.","Stefan Schnabel trained with Ilka Grüning in Germany before his London stage career.","Schnabel appeared on the radio series The Shadow in New York before joining Orson Welles’s Mercury Theatre players."]) {
    await expect(evidence(page)).toContainText(statement);
  }
  await expect(evidence(page).locator('a[href*="www.dhm.de"]')).not.toHaveCount(0);
});
