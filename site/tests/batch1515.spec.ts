import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());
const box = people.filter(p => p.source_records.some(s => s.box === "779"));
function person(name: string) {
  const matches = box.filter(p => p.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Tjerandsen's two index filings remain separate and only one receives the federal appointments", async ({ page }) => {
  const matches = box.filter(p => p.display_name === "Carl Tjerandsen");
  expect(matches).toHaveLength(2);
  expect(matches.map(p => p.identity_status).sort()).toEqual(["ambiguous", "high_confidence"]);
  const matched = matches.find(p => p.identity_status === "high_confidence")!;
  const other = matches.find(p => p.identity_status === "ambiguous")!;
  expect(matched.other_pre_oss_affiliations.map(a => a.canonical_organization)).toEqual(expect.arrayContaining([
    "University of Idaho", "Bureau of Agricultural Economics", "Office of Land Use Coordination",
  ]));
  expect(matched.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(other.other_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${matched.person_id}/`);
  await expect(page.locator('a[href*="GOVPUB-CS1-c8a32080209c260c6988fbc61590627a"]').first()).toBeVisible();
});

test("Tinney's sponsored network program is not a payroll employer or September job", () => {
  const p = person("Calvin L Tinney");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({
      canonical_organization: "Mutual Broadcasting System", relationship_type: "professional_affiliation",
      start_date: "1941-08", end_date: "1943-08",
    }),
    expect.objectContaining({ start_date: "1943-09-27", relationship_type: "military_assignment" }),
  ]));
});

test("Tisch and Tobari's education is distinct from accession, and Titiev's earlier federal job is retained", () => {
  const tisch = person("Laurence A Tisch");
  expect(tisch.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "New York University", relationship_type: "student" }),
    expect.objectContaining({ canonical_organization: "University of Pennsylvania", relationship_type: "student", end_date: "1943" }),
    expect.objectContaining({ start_date: "1942-12-10", role_title: "Army reserve accession; activation unknown" }),
  ]));
  expect(tisch.immediate_pre_oss_affiliations).toHaveLength(0);
  const tobari = person("Joseph M Tobari");
  expect(tobari.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(tobari.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "University of Utah", relationship_type: "student",
  }));
  const titiev = person("Mischa Titiev");
  expect(titiev.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Harvard University", relationship_type: "student", end_date: "1935" }),
    expect.objectContaining({ canonical_organization: "National Park Service", relationship_type: "employment", start_date: "1935" }),
  ]));
  expect(titiev.immediate_pre_oss_affiliations).toHaveLength(0);
});

test("disputed affiliations appear only in the profile's clearly labeled conflict section", async ({ page }) => {
  const affected = people.flatMap(p => {
    const affiliations = [...p.immediate_pre_oss_affiliations, ...p.last_civilian_pre_service, ...p.other_pre_oss_affiliations];
    const conflicts = [...new Set(affiliations.filter(a => a.claim_confidence === "conflicting" || a.publication_status === "conflicting")
      .map(a => a.affiliation_id))];
    return conflicts.length ? [{ id: p.person_id, conflicts }] : [];
  });
  expect(affected.length).toBeGreaterThan(0);
  for (const { id, conflicts } of affected) {
    await page.goto(`./people/${id}/`);
    const section = page.getByRole("region", { name: "Evidence conflicts" });
    await expect(section).toBeVisible();
    await expect(section.locator("[data-disputed-affiliation]")).toHaveCount(conflicts.length);
    for (const conflict of conflicts) {
      await expect(section.locator(`[data-disputed-affiliation="${conflict}"]`)).toHaveCount(1);
      await expect(page.locator(`[data-affiliation="${conflict}"]`)).toHaveCount(0);
    }
  }
});
