import { expect, test, type Page } from "@playwright/test";

const previous = (page: Page) => page.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });

test("Herbert Block: two records kept qualified", async ({ page }) => {
  await page.goto("people/d18776c2-d7f7-5deb-8978-c83415f72ee7/");
  for (const role of ["University of Freiburg","University of Madrid"]) {
    await expect(previous(page)).toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
  }
  for (const finding of ["The State Department records a 1926 doctorate from the University of Freiburg for the Berlin economist Herbert Block.","The State Department dates the economist Herbert Block’s lectureship at the University of Madrid to 1934–36."]) {
    await expect(evidence(page)).toContainText(finding);
  }
  await expect(previous(page).getByText(/medium · qualified lead/i)).toHaveCount(2);
  await expect(evidence(page).locator('a[href*="upload.wikimedia.org"]')).not.toHaveCount(0);
});

test("William T Dewart Jr.: the junior officer and his father", async ({ page }) => {
  await page.goto("people/60fde37e-28cc-53df-a62c-2382ec797a1b/");
  for (const role of ["Newspaper secretary"]) {
    await expect(previous(page)).toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
  }
  for (const finding of ["William Thompson Dewart Jr. was secretary of the New York Sun in 1933. His father was the paper’s editor and publisher."]) {
    await expect(evidence(page)).toContainText(finding);
  }
  await expect(evidence(page).locator('a[href*="time.com"]')).not.toHaveCount(0);
});

test("Otto C Doering Jr.: the partnership is not the 1932 case", async ({ page }) => {
  await page.goto("people/2ef6578c-fec4-5ddd-bf81-8fad0bd18564/");
  for (const role of ["Law partner"]) {
    await expect(previous(page)).toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
  }
  for (const finding of ["Otto C. Doering, Jr. joined William J. Donovan’s law practice before the war. The National Park Service identifies him as a partner."]) {
    await expect(evidence(page)).toContainText(finding);
  }
  await expect(evidence(page).locator('a[href*="www.nps.gov"]')).not.toHaveCount(0);
});

test("Brooke Dolan: schooling is not a salary", async ({ page }) => {
  await page.goto("people/9a901b0b-c8ab-5346-aa02-55ad836484f1/");
  for (const role of ["Harvard University","Princeton University","St. Paul’s School"]) {
    await expect(previous(page)).toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
  }
  for (const finding of ["The Academy of Natural Sciences lists St. Paul’s School among the schools attended by Brooke Dolan II.","The Academy of Natural Sciences lists Princeton University among the schools attended by Brooke Dolan II.","The Academy of Natural Sciences lists Harvard University among the schools attended by Brooke Dolan II."]) {
    await expect(evidence(page)).toContainText(finding);
  }
});

test("Robert B Ekvall: employment, contributions and a declined offer", async ({ page }) => {
  await page.goto("people/f1ccec40-d539-543b-bb20-d59526441edf/");
  for (const role of ["Western Electric","Chicago Daily News","University of Chicago","Nyack Missionary Institute"]) {
    await expect(previous(page)).toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
  }
  for (const finding of ["Robert Brainerd Ekvall studied English at Wheaton College and earned his bachelor’s degree in 1920.","Robert Brainerd Ekvall went to work for Western Electric after college. He declined an offer to edit an employee publication.","While at Western Electric, Robert B Ekvall also wrote book reviews for the Chicago Daily News.","Robert B Ekvall trained for missionary work at the Nyack Missionary Institute before leaving for China.","Robert B Ekvall studied anthropology at the University of Chicago during a break from mission work."]) {
    await expect(evidence(page)).toContainText(finding);
  }
  await expect(evidence(page).locator('a[href*="www2.wheaton.edu"]')).not.toHaveCount(0);
});

test("Eugene Fodor: interpreting predates the guide", async ({ page }) => {
  await page.goto("people/7f837b0a-599d-53c4-a9d7-01b0da7384ff/");
  for (const role of ["French Line","University of Grenoble","Shipboard interpreter"]) {
    await expect(previous(page)).toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
  }
  for (const finding of ["Eugene Fodor studied at the Sorbonne before taking interpreting work on passenger ships.","Jim Powell also places Eugene Fodor at the University of Grenoble before his shipping job.","Eugene Fodor worked as an interpreter for the French Line before publishing his first European guide in 1936."]) {
    await expect(evidence(page)).toContainText(finding);
  }
  await expect(previous(page).getByText(/medium · qualified lead/i)).toHaveCount(1);
  await expect(evidence(page).locator('a[href*="www.latimes.com"]')).not.toHaveCount(0);
});

test("James Gaul: competing teaching accounts", async ({ page }) => {
  await page.goto("people/b478934d-1e4e-5eff-9d5a-3b64b6043046/");
  for (const role of ["Brooklyn College","American High School for Boys in Paris","State Department"]) {
    await expect(previous(page)).toContainText(role);
    await expect(civilian(page)).not.toContainText(role);
  }
  for (const finding of ["A 1945 notice reports that James Harvey Gaul taught at the American High School for Boys in Paris after graduating from Harvard.","The Diapason places James Harvey Gaul at Brooklyn College teaching anthropology in 1940.","James Harvey Gaul served with the U.S. State Department in Washington before entering the Navy."]) {
    await expect(evidence(page)).toContainText(finding);
  }
  await expect(previous(page).getByText(/medium · qualified lead/i)).toHaveCount(2);
  await expect(evidence(page).locator('a[href*="sgcimages.s3.amazonaws.com"]')).not.toHaveCount(0);
});

test("Admission to the bar does not establish a Justice Department position", async ({ page }) => {
  await page.goto("people/639a4e30-5285-5147-8e9e-37147f053062/");
  await expect(evidence(page)).toContainText("1942");
  await expect(previous(page)).not.toContainText("Department of Justice");
  await expect(civilian(page)).not.toContainText("Supreme Court");
});
