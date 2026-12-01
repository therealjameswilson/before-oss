import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const cohort = () => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.pdf_page === 275));
const named = (name: string) => cohort().filter(p => p.display_name === name);

test("page 275 saves 45 first reviews without discarding any original rows", () => {
  expect(cohort()).toHaveLength(45);
  expect(cohort().flatMap(p => p.source_records.filter(r => r.pdf_page === 275))).toHaveLength(46);
  expect(cohort().every(p => p.research_status !== "not_started" && p.research_attempt_count === 1)).toBe(true);
  const [ira] = named("Ira N Levy");
  expect(ira.source_records.filter(r => r.pdf_page === 275)).toHaveLength(2);
  expect(ira.claims).toHaveLength(1);
  expect(ira.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({ relationship_type: "student" }));
  const stuarts = named("Stuart M Levine");
  expect(stuarts).toHaveLength(2);
  expect(stuarts[0].possible_duplicate_group).toBe(stuarts[1].possible_duplicate_group);
  expect(stuarts.map(p => p.claims.length).sort()).toEqual([0, 1]);
  expect(named("Robert T Levy")[0].claims).toHaveLength(0);
  expect(named("Chester J Lewandowski")[0].claims).toHaveLength(0);
});

test("Kurt Lewin's earlier employers do not cross to Kurt Levy or imply an immediate job", async ({ page }) => {
  const [lewin] = named("Kurt Lewin");
  expect(named("Kurt Levy")[0].claims).toHaveLength(0);
  expect(lewin.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(lewin.last_civilian_pre_service).toHaveLength(0);
  expect(lewin.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "University of Iowa", relationship_type: "employment", claim_confidence: "high",
  }));
  await page.goto(`./people/${lewin.person_id}/`);
  await expect(page.getByRole("heading", { name: "Kurt Lewin", exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "University of Iowa", exact: true }).first()).toBeVisible();
});

test("Roger Levy's earlier finance work stays qualified and Walter Levy stays in journalism", () => {
  const [roger] = named("Roger Levy");
  expect(roger.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(roger.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Ministry of Finance (France)", claim_confidence: "medium",
    temporal_basis: "temporal_relation_uncertain",
  }));
  const [walter] = named("Walter Levy");
  const affiliations = [...walter.immediate_pre_oss_affiliations, ...walter.other_pre_oss_affiliations];
  expect(affiliations).toHaveLength(2);
  expect(affiliations.every(a => a.sector === "journalism_and_media")).toBe(true);
});
