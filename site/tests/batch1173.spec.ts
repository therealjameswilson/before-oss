import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const cohort = () => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter((p) => p.source_records.some((r) => r.pdf_page === 263));
function profile(name: string) {
  const p = cohort().find((row) => row.display_name === name);
  if (!p) throw new Error(`Missing p. 263 entry: ${name}`);
  return p;
}

test("all distinct original p. 263 rows have saved review dispositions", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap((p) => p.source_records.filter((r) => r.pdf_page === 263))).toHaveLength(46);
  expect(cohort().every((p) => p.research_attempt_count >= 1 &&
    !["not_started", "in_progress", "candidate_found"].includes(p.research_status))).toBe(true);
  expect(profile("[fnu] Lahti").claims).toHaveLength(0);
  expect(profile("Louis Lallou").claims).toHaveLength(0);
  for (const pair of [["Nickolas S Lallas", "Howard F Lalonoe"], ["Dominic P Lalli", "Alfred J Lalotte"]]) {
    const [left, right] = pair.map(profile);
    expect(left.person_id).not.toBe(right.person_id);
    expect(left.research_status).toBe("conflicting_sources");
    expect(right.research_status).toBe("conflicting_sources");
    expect(left.claims).toHaveLength(0);
    expect(right.claims).toHaveLength(0);
  }
});

test("Lageson's CCC work and Army affiliation are separate, cited and not marked immediate", async ({ page }) => {
  const lageson = profile("Clinton A9? Lageson");
  expect(lageson.identity_status).toBe("high_confidence");
  expect(lageson.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(lageson.last_civilian_pre_service).toHaveLength(0);
  expect(lageson.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Civilian Conservation Corps", relationship_type: "government_assignment" }),
    expect.objectContaining({ canonical_organization: "United States Army", relationship_type: "military_assignment", start_date: "1942-11-24" }),
  ]));
  expect(lageson.claims.every((claim) => claim.sources.length === 2)).toBe(true);
  await page.goto(`./people/${lageson.person_id}/`);
  await expect(page.getByRole("link", { name: "Civilian Conservation Corps", exact: true }).first()).toBeVisible();
});

test("candidate work is qualified; education and a postwar teaching job are not adopted as employers", () => {
  const laidlaw = profile("Alan F Laidlaw");
  expect(laidlaw.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Soil Conservation Service", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "University of Minnesota", relationship_type: "student" }),
  ]));
  for (const name of ["Alan F Laidlaw", "Roger Lafont", "Andre Lafontaine"]) {
    const candidate = profile(name);
    expect(candidate.identity_status).toBe("probable");
    expect(candidate.claims.length).toBeGreaterThan(0);
    expect(candidate.claims.every((c) => c.publication_status === "publish_qualified")).toBe(true);
  }
  const lalich = profile("Nick A Lalich");
  expect(lalich.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Ohio University", relationship_type: "student" }),
  ]));
  expect(JSON.stringify(lalich.last_civilian_pre_service)).not.toContain("Kennard Junior High School");
  expect(profile("Marilyn Lahmer").claims.some((c) => c.claim_text.includes("Smith College"))).toBe(true);
});
