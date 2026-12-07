import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());
const person = (name: string) => people().find(x => x.display_name === name)!;

test("discrepant Army cards do not publish Tashiro or Rudolf Tate occupations", async ({ page }) => {
  const all = people();
  for (const name of ["Yukio Tashiro", "Rudolf Tate"]) {
    const p = all.find(x => x.display_name === name)!;
    expect(p.identity_status).toBe("conflicting");
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
    await page.goto(`./people/${p.person_id}/`);
    await expect(page.locator("h1")).toContainText(name);
  }
});

test("the two Solon Tate filings stay separate and accession is not transfer", async ({ page }) => {
  const rows = people().filter(x => x.display_name === "Solon H Tate");
  expect(rows).toHaveLength(2);
  const p = rows.find(x => x.identity_status === "confirmed")!;
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "military_assignment", start_date: "1940-10-01", end_date: null,
  }));
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(rows.find(x => x.identity_status === "ambiguous")!.other_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="BISHOP%2C%20ROBERT_0060.pdf"]').first()).toBeVisible();
});

test("Taub's named employer, reported Boston work, and Army posting remain distinct", async ({ page }) => {
  const p = person("Kurt L Taub");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ organization_name_as_found: "Schenker u. Co.", start_date: "1926", end_date: null }),
    expect.objectContaining({ organization_name_as_found: "Camp Croft", relationship_type: "military_assignment" }),
  ]));
  expect(p.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    organization_name_as_found: "unnamed upholstery shop in Boston", end_date: null,
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="2007_2_1_lukes.pdf"]').first()).toBeVisible();
});

test("Taylor's committee membership is not an employer and his Paris role is cited", async ({ page }) => {
  const p = person("Edmond L Taylor");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "employment", end_date: "1940" }),
    expect.objectContaining({ organization_name_as_found: "Committee for National Morale", relationship_type: "professional_affiliation" }),
  ]));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="article-abstract/4/4/630"]').first()).toBeVisible();
});

test("Tassinari's wartime overlap is not presented as an exact transfer", async ({ page }) => {
  const p = person("Ennio Tassinari");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ role_title: "Elementary school student; institution unnamed", relationship_type: "student" }),
    expect.objectContaining({ role_title: "ORI formation and wartime participation", end_date: null }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="30-31_TASSINARI.pdf"]').first()).toBeVisible();
});
