import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());
function person(name: string) {
  const matches = people.filter(p => p.display_name === name && p.source_records.some(r => r.box === "781"));
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("the Tolmans' employment and education do not move between files", () => {
  const edward = person("Edward C Tolman");
  const ruth = person("Ruth Tolman");
  expect(edward.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(edward.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "University of California, Berkeley", relationship_type: "employment", end_date: null,
  }));
  expect(ruth.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "University of California, Berkeley", relationship_type: "student" }),
    expect.objectContaining({ canonical_organization: "United States Department of Agriculture", relationship_type: "employment" }),
  ]));
});

test("Tomita's printing employment and forced incarceration display differently", async ({ page }) => {
  const paul = person("Paul Y Tomita");
  const theodore = person("Theodore Tomita");
  expect(paul.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    canonical_organization: "West Coast Printing Company", relationship_type: "self_employment",
  }));
  expect(paul.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Minidoka War Relocation Center", relationship_type: "unknown",
  }));
  expect(theodore.person_id).not.toBe(paul.person_id);
  expect(theodore.identity_status).toBe("ambiguous");
  expect(theodore.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${theodore.person_id}/`);
  await expect(page.getByText("docume", { exact: true })).toHaveCount(0);
});

test("Tomkins's printed note stays on row 25; disputed timing stays outside default affiliations", async ({ page }) => {
  const p = person("Peter Tomkins");
  expect(p.identity_status).toBe("probable");
  expect(p.source_records).toContainEqual(expect.objectContaining({ pdf_page: 470, notes_as_indexed: "docume" }));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("region", { name: "Evidence conflicts" })).toContainText("Allied Force Headquarters");
});

test("Toner's COI role, Tonesk's airline employer, and Tongyai's education render as distinct claims", async ({ page }) => {
  const toner = person("Albert P Toner");
  expect(toner.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    canonical_organization: "Public Buildings Administration, Federal Works Agency",
  }));
  expect(toner.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Coordinator of Information", claim_confidence: "medium",
  }));
  const tonesk = person("Williams Tonesk");
  expect(tonesk.identity_status).toBe("high_confidence");
  expect(tonesk.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(tonesk.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    canonical_organization: "Pan American Airways", claim_confidence: "high", end_date: "1943",
  }));
  await page.goto(`./people/${tonesk.person_id}/`);
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).toContainText("Assistant District Traffic Manager");
  expect(person("Singkata Tongyai").other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Michigan State College", relationship_type: "student", end_date: "1942",
  }));
});
