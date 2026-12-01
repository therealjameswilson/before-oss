import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const cohort = () => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.pdf_page === 274));

const named = (name: string) => cohort().filter(p => p.display_name === name);

test("page 274 reviews all original rows and preserves earlier research", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap(p => p.source_records.filter(r => r.pdf_page === 274))).toHaveLength(46);
  expect(cohort().filter(p => p.research_attempt_count === 1)).toHaveLength(45);
  expect(named("Jane Lester")[0].research_attempt_count).toBe(14);
  expect(cohort().every(p => !["not_started", "in_progress", "candidate_found"].includes(p.research_status))).toBe(true);
  for (const name of ["Gus Levathes","Constantine Levathes","Regina Levander","Rena Levander","George Levetine"]) {
    expect(named(name).length).toBeGreaterThan(0);
    expect(named(name).flatMap(p => p.claims)).toHaveLength(0);
  }
});

test("only the independently corroborated Lesout filing has the qualified French Line job", async ({ page }) => {
  const people = named("Edmond Lesout");
  expect(people).toHaveLength(2);
  expect(people[0].possible_duplicate_group).toBeTruthy();
  expect(people[0].possible_duplicate_group).toBe(people[1].possible_duplicate_group);
  const p = people.find(value => value.research_status === "needs_temporal_review")!;
  expect(people.find(value => value !== p)?.claims).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Compagnie Générale Transatlantique", claim_confidence: "medium", relationship_type: "employment",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("link", { name: "Compagnie Générale Transatlantique", exact: true }).first()).toBeVisible();
});

test("Jaques Leroyer keeps the original index form and has only a qualified French affiliation", async ({ page }) => {
  const [p] = named("Jaques Leroyer");
  expect(p.research_status).toBe("needs_identity_review");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Confrérie Notre-Dame (CND–Castille)", claim_confidence: "medium", relationship_type: "professional_affiliation",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("heading", { name: "Jaques Leroyer", exact: true })).toBeVisible();
  await expect(page.getByText("Resistance network member (possible identity)", { exact: true }).first()).toBeVisible();
});
