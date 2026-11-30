import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let entries: PersonProfile[] | undefined;
function cohort() {
  entries ??= (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
    .filter((p) => p.source_records.some((r) => r.pdf_page === 252));
  return entries;
}
function profile(name: string) {
  const found = cohort().find((p) => p.display_name === name);
  if (!found) throw new Error(`Missing page 252 profile for ${name}`);
  return found;
}

test("all printed page 252 rows have distinct reviewed profiles", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap((p) => p.source_records.filter((r) => r.pdf_page === 252))).toHaveLength(46);
  expect(cohort().every((p) => p.research_attempt_count >= 1 &&
    !["not_started", "candidate_found", "in_progress"].includes(p.research_status))).toBe(true);
  const carola = profile("Carola Kittredge");
  expect(carola.research_status).toBe("needs_identity_review");
  expect(carola.claims).toHaveLength(0);
  for (const name of ["Maurice J Kleibert", "Maurice J Kliebert", "Abraham J Klausner"]) {
    expect(profile(name).claims).toHaveLength(0);
  }
});

test("Frances Kleeman's 1941 employer and wartime agency disagreement render separately", async ({ page }) => {
  const p = profile("Frances A Kleeman");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Miss Fine’s School", relationship_type: "employment", claim_confidence: "high" }),
    expect.objectContaining({ canonical_organization: "Barnard College", relationship_type: "student" }),
  ]));
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByText(/1940–41 school year/).first()).toBeVisible();
  await expect(page.getByRole("heading", { name: "Evidence conflicts" })).toBeVisible();
  await expect(page.getByText(/went overseas with O\.W\.I\./).first()).toBeVisible();
});

test("the Kjelness roster has a qualified unit and no named dock employer", async ({ page }) => {
  const p = profile("Edward E Kjelness");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "military_assignment", claim_confidence: "medium" }),
    expect.objectContaining({ role_title: "Longshoreman or stevedore", claim_confidence: "high", relationship_type: "unknown" }),
  ]));
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByText(/Company C/i).first()).toBeVisible();
});

test("Kizer's petroleum code does not appear as a documented oil-company job", async ({ page }) => {
  const p = profile("Lee E Kizer");
  expect(p.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ role_title: "Petroleum production work", relationship_type: "unknown", claim_confidence: "medium" }),
  ]);
  await page.goto("./oil-companies/");
  await expect(page.getByRole("heading", { level: 1, name: "Oil Companies" })).toBeVisible();
  await expect(page.getByRole("link", { name: "Lee E Kizer" })).toHaveCount(0);
});
