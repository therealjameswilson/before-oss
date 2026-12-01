import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const profiles = () => snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const cohort = () => profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 267));
function profile(name: string) {
  const p = profiles().find((person) => person.display_name === name);
  if (!p) throw new Error(`Missing indexed entry: ${name}`);
  return p;
}

test("all 46 printed page entries are retained across 45 individually reviewed profiles", () => {
  expect(cohort()).toHaveLength(45);
  expect(cohort().flatMap((p) => p.source_records.filter((r) => r.pdf_page === 267))).toHaveLength(46);
  expect(cohort().every((p) => p.research_attempt_count > 0 &&
    !["not_started", "in_progress", "candidate_found"].includes(p.research_status))).toBe(true);
  const reynold = profile("Reynold W Larson");
  expect(reynold.source_records.filter((r) => r.pdf_page === 267)).toHaveLength(2);
  expect(reynold.claims).toHaveLength(1);
  for (const [first, other] of [
    ["William F Larson", "William F Larsen"],
    ["Clinton B Laughead Jr.", "Clinton Langhead"],
    ["Edmund J Laudie", "Edmund J Lavoie"],
  ]) {
    const a = profile(first);
    const b = profile(other);
    expect(a.person_id).not.toBe(b.person_id);
    expect(a.possible_duplicate_group).toBeTruthy();
    expect(a.possible_duplicate_group).toBe(b.possible_duplicate_group);
    expect(a.claims).toHaveLength(0);
  }
});

test("Laussucq's archival spelling and earlier affiliations don't create a civilian employer", async ({ page }) => {
  const p = profile("Henry L Lassucq");
  expect(p.identity_status).toBe("high_confidence");
  expect(p.name_variants).toContain("Henri Laurent Laussucq");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "France Forever", relationship_type: "professional_affiliation", start_date: "1940-08-29" }),
    expect.objectContaining({ canonical_organization: "Salmagundi Club", relationship_type: "professional_affiliation", start_date: "1927" }),
    expect.objectContaining({ canonical_organization: "French Army", relationship_type: "military_assignment" }),
  ]));
  expect(p.claims.every((claim) => claim.claim_confidence === "high" && claim.sources.length >= 2)).toBe(true);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("link", { name: "France Forever", exact: true }).first()).toBeVisible();
});

test("uncertain identity and later affiliations do not inflate pre-OSS employment", () => {
  const latta = profile("Jane Latta");
  expect(latta.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(latta.last_civilian_pre_service).toHaveLength(0);
  expect(latta.other_pre_oss_affiliations.map((a) => a.relationship_type)).toEqual(["student", "student"]);
  expect(profile("Aladar Laszlo").claims).toHaveLength(1);
  expect(profile("Aladar Laszlo").claims[0].claim_confidence).toBe("medium");
  for (const name of ["Joan M Latno", "Murial E Laskoff", "Charles B Lascelles Jr.", "Arthur J Lasance"]) {
    expect(profile(name).claims).toHaveLength(0);
  }
});
