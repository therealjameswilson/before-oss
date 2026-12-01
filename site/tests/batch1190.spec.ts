import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const cohort = () => (snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.pdf_page === 280));
const named = (name: string) => cohort().find(p => p.display_name === name)!;

test("every printed row on page 280 is reviewed and ambiguous pairs remain independent", () => {
  const page = cohort();
  expect(page).toHaveLength(46);
  expect(page.flatMap(p => p.source_records.filter(r => r.pdf_page === 280))).toHaveLength(46);
  expect(page.every(p => p.research_status !== "not_started")).toBe(true);
  for (const pair of [["Adolf Lium", "Adolf J Livim"], ["Richard P Lochner", "Richard P Lockner"],
    ["Stacey Lloyd", "Kwong W Lo"]]) {
    const [a, b] = pair.map(named);
    expect(a.person_id).not.toBe(b.person_id);
    expect(a.possible_duplicate_group).toBe(b.possible_duplicate_group);
    expect(a.claims).toHaveLength(0);
    expect(b.claims).toHaveLength(0);
  }
});

test("Goodhue Livingston's public profile distinguishes municipal office from Pathé", async ({ page }) => {
  const person = named("Goodhue Livingston Jr.");
  expect(person.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "government_assignment", canonical_organization: "New York City Board of Health",
    temporal_basis: "strongly_date_bounded",
  }));
  expect(person.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "employment", employer_name_status: "named", organization_name_as_found: "Pathé",
  }));
  expect(person.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("heading", { name: "Goodhue Livingston Jr.", exact: true })).toBeVisible();
  await expect(page.getByText("Secretary to the Board of Health", { exact: true }).first()).toBeVisible();
});

test("Livermore's legal work and Lochard's French Army assignment do not claim employers", () => {
  expect(named("Russell B Livermore").other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "New York lawyer", employer_name_status: "unnamed", canonical_organization: null,
  }));
  const lochard = named("Joseph Lochard");
  expect(lochard.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "French Army officer, Russian Section",
    canonical_organization: "Service de Renseignements (French Army)",
    relationship_type: "military_assignment",
  }));
  expect(lochard.immediate_pre_oss_affiliations).toHaveLength(0);
});
