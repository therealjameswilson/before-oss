import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());

test("Szumowski's earlier Polish assignments are dated without replacing his indexed spelling", async ({ page }) => {
  const p = people().find(x => x.display_name === "Tadeuss Szumowski")!;
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({
      canonical_organization: "Legation of the Republic of Poland in Stockholm",
      relationship_type: "government_assignment", start_date: "1936-11-01",
    }),
    expect.objectContaining({
      canonical_organization: "Polish government-in-exile Ministry of National Defence",
      relationship_type: "government_assignment", start_date: "1942-12",
    }),
  ]));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("h1")).toContainText("Tadeuss Szumowski");
  await expect(page.locator('a[href*="Urzednicy_sluzby_zagranicznej"]').first()).toBeVisible();
});

test("the conflicting Sysko card no longer supplies an occupation on either filing", async ({ page }) => {
  const profiles = people();
  const stevan = profiles.find(x => x.display_name === "Stevan J Sysko")!;
  const stephen = profiles.find(x => x.display_name === "Stephen J Sysko")!;
  expect(stevan.identity_status).toBe("conflicting");
  expect(stephen.identity_status).toBe("ambiguous");
  for (const p of [stevan, stephen]) {
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
    await page.goto(`./people/${p.person_id}/`);
    await expect(page.locator("h1")).toContainText(p.display_name);
    await expect(page.getByText("Occupations in manufacture of paper goods", { exact: true })).toHaveCount(0);
  }
});

test("Becker attendance is a qualified education claim, not an immediate affiliation or employer", async ({ page }) => {
  const p = people().find(x => x.display_name === "Anna G Szynal")!;
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Becker College", relationship_type: "student", end_date: null,
  }));
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("Becker College");
});

test("Syrstad's dated Army entry stays distinct from the 99th Infantry posting", async ({ page }) => {
  const p = people().find(x => x.display_name === "Morris A Syrstad")!;
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army", start_date: "1940-10-30",
  }));
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army, 99th Infantry Battalion (Separate)", start_date: null,
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("October 30, 1940");
});
