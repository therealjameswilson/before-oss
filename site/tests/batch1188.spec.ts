import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const all = () => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[]);
const cohort = () => all().filter(p => p.source_records.some(r => r.pdf_page === 278));
const named = (name: string) => cohort().filter(p => p.display_name === name);

test("page 278 reviews all source rows and does not merge three separate pairs", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap(p => p.source_records.filter(r => r.pdf_page === 278))).toHaveLength(46);
  expect(cohort().every(p => p.research_status !== "not_started")).toBe(true);
  const lindsays = [...named("Frank Lindsay"), ...named("Franklin A Lindsay")];
  const lindblads = named("William C Lindblad");
  for (const records of [lindsays, lindblads]) {
    expect(records).toHaveLength(2);
    expect(records[0].person_id).not.toBe(records[1].person_id);
    expect(records[0].possible_duplicate_group).toBe(records[1].possible_duplicate_group);
    expect(records.every(p => p.claims.length === 0)).toBe(true);
  }
  expect(named("Franklin A Lindsay")[0].research_attempt_count).toBe(2);
  const perttis = named("Pertti J. C. Lindfors");
  expect(perttis).toHaveLength(2);
  expect(perttis.map(p => p.claims.length).sort()).toEqual([0, 1]);
});

test("Lindvall's immediate affiliation is Army artillery, not civilian employment", async ({ page }) => {
  const [p] = named("Robert M Lindvall");
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army", role_title: "Artillery soldier",
    relationship_type: "military_assignment", claim_confidence: "high",
  }));
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Augustana College (Rock Island)", relationship_type: "student",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("heading", { name: "Robert M Lindvall", exact: true })).toBeVisible();
  await expect(page.getByText("Artillery soldier", { exact: true }).first()).toBeVisible();
});

test("authorship is qualified and a combined filling-station code names no company", () => {
  const [linn] = named("Bettina Linn");
  expect(linn.claims).toHaveLength(1);
  expect(linn.claims[0].publication_status).toBe("publish_qualified");
  expect(named("Betty J Linne")[0].claims).toHaveLength(0);
  expect(named("Fanshawe Lindsley")[0].claims).toHaveLength(0);
  const [linscott] = named("Richard E Linscott");
  expect(linscott.other_pre_oss_affiliations[0].canonical_organization).toBeNull();
  expect(linscott.other_pre_oss_affiliations[0].employer_name_status).toBeNull();
});
