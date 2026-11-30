import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const cohort = () => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter((person) => person.source_records.some((row) => row.pdf_page === 258));
function profile(name: string) {
  const person = cohort().find((p) => p.display_name === name);
  if (!person) throw new Error(`Missing page 258 profile: ${name}`);
  return person;
}

test("page 258 preserves original rows and does not equate uncertain field variants", () => {
  expect(cohort()).toHaveLength(45);
  expect(cohort().flatMap((p) => p.source_records.filter((r) => r.pdf_page === 258))).toHaveLength(46);
  expect(cohort().every((p) => p.research_attempt_count >= 1 &&
    !["not_started", "in_progress", "candidate_found"].includes(p.research_status))).toBe(true);
  expect(profile("David Krech").source_records.map((r) => r.indexed_last_name)).toEqual(["Krech", "Krechevsky"]);
  expect(profile("Hilda S Krech").claims).toHaveLength(0);
  expect(profile("Steve Kranik").research_status).toBe("needs_identity_review");
  expect(profile("Steve Kranik").claims).toHaveLength(0);
  expect(profile("Leroy P Kramer").claims).toHaveLength(0);
  expect(profile("Paul L Kraus").claims).toHaveLength(1);
  expect(profile("Paul L Krauss").claims).toHaveLength(0);
});

test("a documented Army-to-OSS pathway and its earlier schooling render separately", async ({ page }) => {
  const p = profile("Richard F Kranstover");
  expect(p.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "United States Army", relationship_type: "military_assignment", claim_confidence: "high" }),
  ]);
  expect(p.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "Whitefish Bay High School", relationship_type: "student", claim_confidence: "high" }),
  ]);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.claims.every((c) => c.sources.length > 0)).toBe(true);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("link", { name: "United States Army", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "Whitefish Bay High School", exact: true }).first()).toBeVisible();
});

test("teaching posts and tentative education remain evidence-bounded", () => {
  const p = profile("Richard Krautheimer");
  expect(p.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "Vassar College", relationship_type: "employment" }),
  ]);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "University of Louisville", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "University of Marburg", relationship_type: "professional_affiliation" }),
  ]));
  const k = profile("Benjamin A Krasniansky");
  expect(k.research_status).toBe("needs_identity_review");
  expect(k.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(k.last_civilian_pre_service).toHaveLength(0);
  expect(k.other_pre_oss_affiliations.map(a => a.canonical_organization).sort()).toEqual(["Princeton University", "University of Illinois"]);
  expect(k.other_pre_oss_affiliations.every((a) => a.relationship_type === "student" &&
    a.claim_confidence === "medium" && a.publication_status === "publish_qualified")).toBe(true);
});
