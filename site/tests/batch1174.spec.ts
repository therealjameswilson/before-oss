import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const cohort = () => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter((p) => p.source_records.some((r) => r.pdf_page === 264));
function profile(name: string) {
  const p = cohort().find((row) => row.display_name === name);
  if (!p) throw new Error(`Missing p. 264 entry: ${name}`);
  return p;
}

test("all page 264 rows receive a review without collapsing alternatives", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap((p) => p.source_records.filter((r) => r.pdf_page === 264))).toHaveLength(46);
  expect(cohort().every((p) => p.research_attempt_count >= 1 &&
    !["not_started", "in_progress", "candidate_found"].includes(p.research_status))).toBe(true);
  for (const name of ["George E Lambert", "Richard H Lambert", "Charles L Lancaster"]) {
    expect(profile(name).research_status).toBe("conflicting_sources");
    expect(profile(name).claims).toHaveLength(0);
  }
  for (const name of ["Dominic J Lamonica", "Martha H Lampson", "Mary L Lamme", "Rene Lambert"]) {
    expect(profile(name).research_status).toBe("needs_identity_review");
    expect(profile(name).claims).toHaveLength(0);
  }
});

test("the economist's employer is not a school and not borrowed by another filing", async ({ page }) => {
  const landsberg = profile("Hans H Landsberg");
  const landesberg = profile("Hans H Landesberg");
  expect(landsberg.person_id).not.toBe(landesberg.person_id);
  expect(landsberg.possible_duplicate_group).toBeTruthy();
  expect(landsberg.possible_duplicate_group).toBe(landesberg.possible_duplicate_group);
  expect(landesberg.claims).toHaveLength(0);
  expect(landsberg.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(landsberg.last_civilian_pre_service).toHaveLength(0);
  expect(landsberg.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "National Bureau of Economic Research", relationship_type: "employment", claim_confidence: "high" }),
    expect.objectContaining({ canonical_organization: "London School of Economics and Political Science", relationship_type: "student", end_date: "1936" }),
    expect.objectContaining({ canonical_organization: "Columbia University", relationship_type: "student" }),
  ]));
  await page.goto(`./people/${landsberg.person_id}/`);
  await expect(page.getByRole("link", { name: "National Bureau of Economic Research", exact: true }).first()).toBeVisible();
});

test("dated WAAC and Army categories remain unnamed and time-qualified", () => {
  const landry = profile("Charlotte S Landry");
  expect(landry.claims).toHaveLength(1);
  expect(landry.claims[0].claim_confidence).toBe("medium");
  expect(landry.claims[0].publication_status).toBe("publish_qualified");
  expect(landry.claims[0].claim_text).toContain("Women's Army Auxiliary Corps");
  expect(landry.claims[0].sources).toHaveLength(4);
  expect(landry.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "Stenographer or typist", relationship_type: "unknown",
    temporal_basis: "temporal_relation_uncertain",
  }));
  expect(profile("Thomas P Lambe").other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "student", role_title: "Student (Army entry category)",
  }));
  expect(profile("Elmo J Lambert").claims[0].claim_confidence).toBe("high");
  expect(profile("Friedrich Lammerhird").claims).toHaveLength(0);
});
