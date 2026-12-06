import { expect, test } from "@playwright/test";

const staged = process.env.BEFORE_OSS_EXPECT_BOX682 === "1";
const alias = "7441d56d-1b5a-5ce6-a724-8e42dfaa1ba8";
const canonical = "8c645beb-4287-5b8d-b020-3418dcf097b1";
const earlier = "Earlier pre-OSS affiliations";
const civilian = "Last civilian employer before service";
const earlierOrObserved = /Earlier pre-OSS affiliations|Other documented affiliations and occupations/;

test("both names resolve to the same profile without conflating the appointment and study", async ({ page }) => {
  expect((await page.goto(`./people/${canonical}/`))?.ok()).toBeTruthy();
  const main = page.locator("main");
  test.skip(!staged && !(await main.getByText("German Department summer appointment", { exact: true }).count()), "Box 682 is not in this snapshot.");
  await expect(main).toContainText("Hildegarde R. Scheibe");
  const index = page.getByRole("region", { name: "How the person appears in the index" });
  await expect(index).toContainText("485");
  await expect(index).toContainText("682");
  await expect(index).toContainText("Marsales");
  await expect(index).toContainText("Scheibe");
  const last = page.getByRole("region", { name: civilian });
  await expect(last).toContainText("German Department summer appointment");
  await expect(last).not.toContainText("Knox");
  await expect(page.getByRole("region", { name: earlier })).toContainText("Graduate study in German");
  await expect(page.getByRole("region", { name: earlier })).toContainText("Knox School");
  await page.goto(`./people/${alias}/`);
  await expect(page).toHaveURL(new RegExp(`/people/${canonical}/$`));
  await expect(page.getByRole("heading", { level: 1, name: "Hildegarde R Marsales" })).toBeVisible();
  await page.goto("./organizations/652b594e-5830-51d0-8e23-284fb71ff482/");
  await expect(page).toHaveURL(/\/organizations\/0e3bf9dc-d2d2-50c2-aac6-f27d28edd7f4\/$/);
  await expect(page.getByRole("heading", { level: 1, name: "Knox School" })).toBeVisible();
});

test("Schehl's research placement is not his final employer", async ({ page }) => {
  expect((await page.goto("./people/4c5e62b9-798d-5f0b-a5aa-16c8415b75b4/"))?.ok()).toBeTruthy();
  const work = page.getByRole("region", { name: earlier });
  test.skip(!staged && !(await work.getByText("University of Graz", { exact: true }).count()), "Box 682 is not in this snapshot.");
  await expect(work).toContainText("University of Graz");
  await expect(work).toContainText("Research placement supported by a scholarship");
  await expect(page.getByRole("region", { name: civilian })).toContainText("Portsmouth Priory School");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Bristol");
});

test("Scheffer's named editorial work is documented earlier without inventing an endpoint", async ({ page }) => {
  expect((await page.goto("./people/05eed329-9a5e-5809-9add-cb8cfebfeac2/"))?.ok()).toBeTruthy();
  const work = page.getByRole("region", { name: earlierOrObserved });
  test.skip(!staged && !(await work.getByText("Editor-in-chief", { exact: true }).count()), "Box 682 is not in this snapshot.");
  await expect(work).toContainText("Berliner Tageblatt");
  await expect(work).toContainText("April 1934");
  await expect(work).toContainText("Hollandsch Nieuwsbüro");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Berliner Tageblatt");
});

test("minor spelling and token differences do not become employer names or false identity conflicts", async ({ page }) => {
  expect((await page.goto("./people/b10accf9-b204-55b3-8aef-bb92b186ba43/"))?.ok()).toBeTruthy();
  const work = page.getByRole("region", { name: earlierOrObserved });
  test.skip(!staged && !(await work.getByText("Wholesale managers category", { exact: true }).count()), "Box 682 is not in this snapshot.");
  await expect(page.getByRole("heading", { level: 1, name: "James W Schenider" })).toBeVisible();
  await expect(page.locator("main")).toContainText("James W. Schneider");
  await expect(work).toContainText("Wholesale managers category");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Wholesale managers category");
  expect((await page.goto("./people/9b3bce8a-4eee-5e68-92bf-4136a283091f/"))?.ok()).toBeTruthy();
  await expect(page.locator("main")).toContainText("rejoining them yields the printed Scheur");
  await expect(page.getByRole("region", { name: earlierOrObserved })).toContainText("Sales clerks category");
});
