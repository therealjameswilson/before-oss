import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
function people() {
  return snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
}
function byName(name: string, pdfPage = 254) {
  const found = people().find((p) => p.display_name === name &&
    p.source_records.some((r) => r.pdf_page === pdfPage));
  if (!found) throw new Error(`Missing ${name} on page ${pdfPage}`);
  return found;
}

test("page 254 retains every printed row and its review outcome", () => {
  const cohort = people().filter((p) => p.source_records.some((r) => r.pdf_page === 254));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 254))).toHaveLength(46);
  expect(cohort.every((p) => p.research_attempt_count >= 1 &&
    !["not_started", "in_progress", "candidate_found"].includes(p.research_status))).toBe(true);
  for (const name of ["Royal J Knight", "Hans A Knudsen", "Phillip A Knudtson", "Oscar W Koch"]) {
    expect(byName(name).claims).toHaveLength(0);
  }
});

test("Kobal's civilian employer is listed separately from his Army G-2 transition", async ({ page }) => {
  const p = byName("Andrew Kobal");
  expect(p.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ relationship_type: "military_assignment", temporal_basis: "explicit_immediate" }),
  ]);
  expect(p.last_civilian_pre_service).toEqual([
    expect.objectContaining({ relationship_type: "employment", canonical_organization: "Colt’s Patent Fire Arms Manufacturing Company" }),
  ]);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("link", { name: "Colt’s Patent Fire Arms Manufacturing Company", exact: true }).first()).toBeVisible();
});

test("Kochi's Omaha Sheep Company work predates OSS but is not marked as immediately prior", async ({ page }) => {
  const p = byName("Shinsei P Kochi");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "employment", canonical_organization: "Omaha Sheep Company" }),
    expect.objectContaining({ relationship_type: "professional_affiliation", canonical_organization: "Hokubei Jiji" }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("link", { name: "Omaha Sheep Company", exact: true }).first()).toBeVisible();
});

test("the Knox/Kohn link preserves two rows and counts college evidence only once", () => {
  const john = byName("John J Knox");
  const jean = byName("Jean Kohn", 255);
  expect(john.person_id).not.toBe(jean.person_id);
  expect(john.possible_duplicate_group).toBeTruthy();
  expect(john.possible_duplicate_group).toBe(jean.possible_duplicate_group);
  expect(john.claims).toHaveLength(0);
  expect(jean.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ relationship_type: "student", role_title: "College student in Syracuse" }),
  ]);
  expect(jean.last_civilian_pre_service).toHaveLength(0);
});
