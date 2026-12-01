import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const cohort = () => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter((p) => p.source_records.some((row) => row.pdf_page === 259));
function profile(name: string) {
  const person = cohort().find((p) => p.display_name === name);
  if (!person) throw new Error(`Missing page 259 profile: ${name}`);
  return person;
}

test("page 259 preserves all rows and both unmerged Krishna records", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap((p) => p.source_records.filter((r) => r.pdf_page === 259))).toHaveLength(46);
  expect(cohort().every((p) => p.research_attempt_count >= 1 &&
    !["not_started", "in_progress", "candidate_found"].includes(p.research_status))).toBe(true);
  const pair = cohort().filter((p) => p.display_name === "Elizabeth Krishna");
  expect(pair).toHaveLength(2);
  expect(pair[0].person_id).not.toBe(pair[1].person_id);
  expect(pair[0].possible_duplicate_group).toBeTruthy();
  expect(pair[0].possible_duplicate_group).toBe(pair[1].possible_duplicate_group);
  expect(pair.every((p) => !p.claims.length && p.research_status === "needs_identity_review")).toBe(true);
  expect(profile("Francis J Kruckosky").claims).toHaveLength(1);
  expect(profile("Francis S Kruckosky").claims).toHaveLength(0);
});

test("Kritini's named Washington work renders separately from school and unnamed Hartford work", async ({ page }) => {
  const p = profile("Evelyn C Kritini");
  expect(p.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "United States War Department", relationship_type: "employment", temporal_basis: "explicit_immediate" }),
  ]);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations.filter((a) => a.relationship_type === "student")).toHaveLength(3);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({ canonical_organization: null, employer_name_status: "unnamed" }));
  expect(p.claims.every((c) => c.sources.length > 0)).toBe(true);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("link", { name: "United States War Department", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "Wells College", exact: true }).first()).toBeVisible();
});

test("expo employment stays separate from a production credit and a tentative FCC match", () => {
  const p = profile("John Krimsky");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "New York World’s Fair 1939 and 1940 Incorporated", relationship_type: "employment", claim_confidence: "high" }),
    expect.objectContaining({ canonical_organization: "John Krimsky and Gifford Cochran, Inc.", relationship_type: "professional_affiliation" }),
  ]));
  const tentative = profile("Seymour Krieger");
  expect(tentative.research_status).toBe("needs_identity_review");
  expect(tentative.other_pre_oss_affiliations.map((a) => a.canonical_organization).sort()).toEqual([
    "Antitrust Division, United States Department of Justice", "Federal Communications Commission",
  ]);
  expect(tentative.claims.every((c) => c.publication_status === "publish_qualified")).toBe(true);
});

test("Kronthal's banking is verified; Krivokapich's chronology is not silently fixed", () => {
  const bank = profile("James S Kronthal");
  expect(bank.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Speyer & Co.", relationship_type: "employment", claim_confidence: "confirmed",
    start_date: "1934-10", end_date: "1938",
  }));
  expect(bank.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "Office of the Coordinator of Information", publication_status: "publish_qualified", start_date: "1942-04-07" }),
  ]);
  const disputed = profile("Alexander S Krivokapich");
  expect(disputed.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(disputed.research_status).toBe("conflicting_sources");
  expect(disputed.claims).toContainEqual(expect.objectContaining({ claim_confidence: "conflicting", publication_status: "conflicting" }));
  expect(disputed.other_pre_oss_affiliations.filter((a) => a.claim_confidence === "confirmed").map(a => a.role_title).sort())
    .toEqual(["Architect", "Coffee plant operator"]);
});
