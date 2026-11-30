import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let entries: PersonProfile[] | undefined;
function cohort() {
  return entries ??= (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
    .filter((person) => person.source_records.some((row) => row.pdf_page === 255));
}
function profile(name: string) {
  const person = cohort().find((p) => p.display_name === name);
  if (!person) throw new Error(`Missing ${name} on page 255`);
  return person;
}

test("every page 255 row has a saved review without giving conflicts an occupation", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap((p) => p.source_records.filter((r) => r.pdf_page === 255))).toHaveLength(46);
  expect(cohort().every((p) => p.research_attempt_count >= 1 &&
    !["not_started", "candidate_found", "in_progress"].includes(p.research_status))).toBe(true);
  for (const name of ["Evan E Koger", "Frederick L Koelling", "Henry G Komlos", "Joseph A Kohout", "John G Kofler"]) {
    expect(profile(name).claims).toHaveLength(0);
  }
  expect(profile("Jean Kohn").other_pre_oss_affiliations.filter((a) => a.relationship_type === "student")).toHaveLength(1);
});

test("Koerner's immediate Army post and Office of War Information employment stay separate", async ({ page }) => {
  const p = profile("Henry Koerner");
  expect(p.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "United States Army Corps of Engineers", relationship_type: "military_assignment" }),
  ]);
  expect(p.last_civilian_pre_service).toEqual([
    expect.objectContaining({ canonical_organization: "Office of War Information", relationship_type: "employment" }),
  ]);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Maxwell Bauer Studios", role_title: "Book-jacket designer" }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("link", { name: "Maxwell Bauer Studios", exact: true }).first()).toBeVisible();
});

test("Kollender has a single confirmed claim for a civilian job directly before OSS", async ({ page }) => {
  const p = profile("Mortimer Kollender");
  expect(p.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "National Labor Relations Board", claim_confidence: "confirmed", temporal_basis: "explicit_immediate" }),
  ]);
  expect(p.last_civilian_pre_service).toEqual(p.immediate_pre_oss_affiliations);
  expect(p.claims).toHaveLength(1);
  expect(p.claims[0].sources.some((s) => s.source.stable_url?.includes("victory_19430303"))).toBe(true);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("link", { name: "National Labor Relations Board", exact: true }).first()).toBeVisible();
});

test("earlier civilian roles and unconfirmed chronology retain their qualifications", () => {
  expect(profile("Robert A Koke").last_civilian_pre_service).toEqual([
    expect.objectContaining({ canonical_organization: "Kuta Beach Hotel", relationship_type: "self_employment" }),
  ]);
  const jane = profile("Jane P Kofler");
  expect(jane.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(jane.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "Milwaukee-Downer College", claim_confidence: "medium" }),
  ]);
  expect(profile("Choyei Kondo").other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Sun Life Assurance Company of Canada", relationship_type: "professional_affiliation", temporal_basis: "temporal_relation_uncertain" }),
  ]));
});
