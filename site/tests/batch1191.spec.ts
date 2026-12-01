import { expect, test } from "@playwright/test";
import { readFileSync } from "node:fs";
import type { Organization, PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const cohort = () => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.pdf_page === 281));
const named = (name: string) => cohort().filter(p => p.display_name === name);

test("page 281 has a review beyond discovery for every original, preserving the Loeb and Loconto group", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap(p => p.source_records.filter(r => r.pdf_page === 281))).toHaveLength(46);
  expect(cohort().every(p => p.research_attempt_count >= 2)).toBe(true);
  expect(cohort().every(p => !["in_progress", "candidate_found", "not_started"].includes(p.research_status))).toBe(true);
  const group = [...named("Max Loeb"), ...named("Patsy W Loconto"), ...named("Robert D Loeb")];
  expect(group).toHaveLength(4);
  expect(new Set(group.map(p => p.person_id)).size).toBe(4);
  expect(new Set(group.map(p => p.possible_duplicate_group)).size).toBe(1);
  expect(group.every(p => p.claims.length === 0)).toBe(true);
});

test("Lockwood's employer is the national council and the parent organization is linked separately", async ({ page }) => {
  const [p] = named("William W Lockwood");
  const name = "American Council of the Institute of Pacific Relations";
  expect(p.other_pre_oss_affiliations.filter(a => a.canonical_organization === name)).toHaveLength(2);
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  const orgs = JSON.parse(readFileSync(new URL("../src/data/generated/organizations.json", import.meta.url), "utf8")) as Organization[];
  const council = orgs.find(o => o.canonical_name === name)!;
  const parent = orgs.find(o => o.organization_id === council.parent_organization_id)!;
  expect(parent.canonical_name).toBe("Institute of Pacific Relations");
  expect(parent.organization_id).not.toBe(council.organization_id);
  await page.goto(`./organizations/${council.organization_id}/`);
  await expect(page.getByRole("heading", { name, exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: parent.canonical_name, exact: true })).toHaveAttribute(
    "href", `/before-oss/organizations/${parent.organization_id}/`
  );
});

test("Harvard and Nebraska student status, unnamed factory work and qualified spellings stay distinct", () => {
  const [loft] = named("Robert B Loftfield");
  expect(loft.research_attempt_count).toBe(3);
  expect(loft.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Harvard University", relationship_type: "student", employer_name_status: null,
  }));
  expect(loft.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "Summer factory worker", employer_name_status: "unnamed",
  }));
  expect(loft.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(named("Francis R Loetterle")[0].other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "University of Nebraska", relationship_type: "student",
  }));
  const [loehr] = named("ndrew L Loehr");
  expect(loehr.other_pre_oss_affiliations.every(a => a.claim_confidence === "medium")).toBe(true);
});
