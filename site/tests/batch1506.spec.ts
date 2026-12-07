import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());
const person = (name: string) => people.find(p => p.display_name === name)!;

test("Teutsch's two educational affiliations do not become employers", async ({ page }) => {
  const p = person("Erika Teutsch");
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Swarthmore College", relationship_type: "student",
    temporal_basis: "probable_immediate",
  }));
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Teaneck High School", relationship_type: "student",
  }));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="erika-teutsch-9965475"]').first()).toBeVisible();
});

test("Thackthwaite's commission is distinct from SOE collaboration", async ({ page }) => {
  const p = person("Henry H Thackthwaite");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ role_title: "Second lieutenant", relationship_type: "military_assignment", start_date: "1940-03-30" }),
    expect.objectContaining({ role_title: "British SOE Section RF assignment", start_date: null, end_date: null }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="/34841/supplement/2621/"]').first()).toBeVisible();
});

test("disputed Army cards cannot publish an occupation or merge the other filing", async ({ page }) => {
  for (const name of ["Adrian Terzian", "Leo P Tetrealt"]) {
    const p = person(name);
    expect(p.identity_status).toBe("conflicting");
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
  }
  const p = person("Leo P Tetrault");
  expect(p.identity_status).toBe("ambiguous");
  expect(p.person_id).not.toBe(person("Leo P Tetrealt").person_id);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("heading", { level: 1 })).toContainText("Leo P Tetrault");
});

test("reserve accession dates do not date any civilian work or activation", () => {
  for (const [name, date] of [["Rollin E Terry", "1942-07-28"], ["Joseph Testo", "1942-10-02"]]) {
    const p = person(name);
    expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
      role_title: "Army reserve accession; activation unknown", relationship_type: "military_assignment",
      start_date: date,
    }));
    expect(p.other_pre_oss_affiliations.filter(a => a.relationship_type !== "military_assignment").every(a => a.end_date === null)).toBe(true);
    expect(p.last_civilian_pre_service).toHaveLength(0);
  }
});
