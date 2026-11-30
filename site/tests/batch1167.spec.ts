import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const people = () => snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const cohort = () => people().filter((p) => p.source_records.some((r) => r.pdf_page === 257));
function profile(name: string) {
  const person = people().find((p) => p.display_name === name);
  if (!person) throw new Error(`Missing ${name}`);
  return person;
}

test("every page 257 row has a saved outcome; lookalikes and shared fields remain separate", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap((p) => p.source_records.filter((r) => r.pdf_page === 257))).toHaveLength(46);
  expect(cohort().every((p) => p.research_attempt_count >= 1 &&
    !["not_started", "candidate_found", "in_progress"].includes(p.research_status))).toBe(true);
  const korpita = cohort().filter((p) => p.display_name === "Lawrence Korpita");
  expect(korpita).toHaveLength(2);
  expect(korpita[0].possible_duplicate_group).toBeTruthy();
  expect(korpita[0].possible_duplicate_group).toEqual(korpita[1].possible_duplicate_group);
  expect(korpita.map((p) => p.claims.length).sort()).toEqual([0, 1]);
  const pair = [profile("Dennis N Countouris"), profile("Dennis N Kountouris")];
  expect(pair[0].person_id).not.toBe(pair[1].person_id);
  expect(pair[0].possible_duplicate_group).toBeTruthy();
  expect(pair[0].possible_duplicate_group).toEqual(pair[1].possible_duplicate_group);
  expect(pair[1].claims).toHaveLength(0);
});

test("Lowell work is documented and the exact wartime federal department remains qualified", async ({ page }) => {
  const p = profile("Mary Kourembis");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "City of Lowell, Massachusetts", claim_confidence: "high", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "United States War Department", claim_confidence: "medium", organization_name_as_found: "Department of the Army" }),
    expect.objectContaining({ canonical_organization: "Lowell Commercial College", relationship_type: "student" }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("link", { name: "City of Lowell, Massachusetts", exact: true }).first()).toBeVisible();
});

test("interwar bank employers and earlier military affiliation are not conflated", () => {
  const p = profile("Angel N Kouyoumdjisk");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.other_pre_oss_affiliations.filter((a) => a.relationship_type === "employment")
    .map((a) => a.canonical_organization).sort()).toEqual(["Banque Franco-Belge et Balkanique", "Banque Franco-Bulgare"]);
  expect(p.other_pre_oss_affiliations.filter((a) => a.relationship_type === "professional_affiliation")).toHaveLength(2);
  const r = profile("Rudolf J Kostelecky");
  expect(r.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "United States Army", claim_confidence: "confirmed", end_date: "1943-09-11" }),
  ]);
  expect(r.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: null, role_title: "Machinist" }),
  ]);
  expect(r.claims.every((c) => !c.claim_text.includes("Douglas Aircraft"))).toBe(true);
});

test("biographical aliases do not duplicate claims and documentary chronology is preserved", () => {
  const kosec = profile("Milos Kosec");
  const coster = profile("Melvin Coster");
  expect(kosec.possible_duplicate_group).toEqual(coster.possible_duplicate_group);
  expect(kosec.possible_duplicate_group).toBeTruthy();
  expect(kosec.claims).toHaveLength(2);
  expect(coster.claims).toHaveLength(0);
  const huey = profile("Huey L Kostanick");
  expect(huey.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(huey.research_attempt_count).toBeGreaterThanOrEqual(2);
  expect(huey.other_pre_oss_affiliations.every((a) => a.relationship_type === "student")).toBe(true);
  const kozeni = profile("Kazue Kozeni");
  expect(kozeni.claims).toHaveLength(1);
  expect(kozeni.claims[0].publication_status).toBe("publish_qualified");
});
