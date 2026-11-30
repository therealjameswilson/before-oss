import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let page256: PersonProfile[] | undefined;
function cohort() {
  return page256 ??= (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
    .filter((p) => p.source_records.some((r) => r.pdf_page === 256));
}
function profile(name: string) {
  const person = cohort().find((p) => p.display_name === name);
  if (!person) throw new Error(`Missing ${name} on page 256`);
  return person;
}

test("all 46 printed entries have saved outcomes and the Kopp records remain separate", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap((p) => p.source_records.filter((r) => r.pdf_page === 256))).toHaveLength(46);
  expect(cohort().every((p) => p.research_attempt_count >= 1 &&
    !["not_started", "candidate_found", "in_progress"].includes(p.research_status))).toBe(true);
  const kopp = cohort().filter((p) => p.display_name === "Charles E Kopp");
  expect(kopp).toHaveLength(2);
  const rejected = kopp.find((p) => String(p.source_records[0].box) === "416")!;
  const supported = kopp.find((p) => String(p.source_records[0].box) === "417")!;
  expect(rejected.person_id).not.toEqual(supported.person_id);
  expect(rejected.possible_duplicate_group).toBeTruthy();
  expect(rejected.possible_duplicate_group).toEqual(supported.possible_duplicate_group);
  expect(rejected.claims).toHaveLength(0);
  expect(supported.claims).toHaveLength(1);
});

test("Konig has distinct military, earlier named employment and unnamed last civilian work", async ({ page }) => {
  const p = profile("Jules Konig");
  expect(p.name_variants).toContain("Jules Koenig");
  expect(p.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "United States Army Signal Corps", relationship_type: "military_assignment" }),
  ]);
  expect(p.last_civilian_pre_service).toEqual([
    expect.objectContaining({ organization_id: null, role_title: "Diamond cutter", employer_name_status: "unnamed" }),
  ]);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Belgian Red Cross", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "Belgian Army", relationship_type: "military_assignment" }),
  ]));
  expect(p.claims).toHaveLength(4);
  expect(p.claims.every((c) => c.sources.some((s) => s.source.stable_url?.includes("#page=6")))).toBe(true);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("link", { name: "Belgian Red Cross", exact: true }).first()).toBeVisible();
});

test("schooling, article credits and qualified leads do not become verified employers", () => {
  expect(profile("Edward Korab").other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "University of Iowa", relationship_type: "student" }),
  ]));
  expect(profile("Walter S Kopacz").other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "Westville High School", relationship_type: "student" }),
  ]);
  expect(profile("Robert B Konikow").other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "American Builder", relationship_type: "professional_affiliation" }),
  ]));
  const kook = profile("Edward F Kook");
  expect(kook.research_status).toBe("needs_identity_review");
  expect(kook.claims).toHaveLength(2);
  expect(kook.claims.every((c) => c.claim_confidence === "medium" && c.publication_status === "publish_qualified")).toBe(true);
  for (const name of ["Tatsu Kondo", "Kate Korfer", "Otto H Korican"]) expect(profile(name).claims).toHaveLength(0);
});
