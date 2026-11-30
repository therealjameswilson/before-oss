import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const profiles = () => snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
function person(id: string) {
  const profile = profiles().find((row) => row.person_id === id);
  if (!profile) throw new Error(`Missing profile ${id}`);
  return profile;
}

test("every page 217 source row has a saved first review", () => {
  const cohort = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 217));
  expect(cohort.flatMap((p) => p.source_records.filter((row) => row.pdf_page === 217))).toHaveLength(46);
  expect(cohort.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("Hoshide retains both indexed forms under one profile and the old URL redirects", async ({ page }) => {
  const id = "562ce43a-5894-5fce-816c-857a19ab5677";
  const alternate = "a8085c7a-7238-53e9-b86a-418542206445";
  const hoshide = person(id);
  expect(hoshide.display_name).toBe("Hideo Hoshide");
  expect(hoshide.source_records.map((r) => [r.pdf_page, r.indexed_last_name, r.indexed_first_name])).toEqual([
    [207, "Hideo", "Hoshicle"], [217, "Hoshide", "Hideo"],
  ]);
  expect(profiles().some((p) => p.person_id === alternate)).toBe(false);
  const jobs = hoshide.other_pre_oss_affiliations.filter((a) => a.relationship_type === "employment");
  expect(jobs).toEqual([expect.objectContaining({ organization_name_as_found: "The Japanese American Courier" })]);
  expect(hoshide.immediate_pre_oss_affiliations).toEqual([]);
  await page.goto(`./people/${alternate}/`);
  await expect(page).toHaveURL(new RegExp(`/before-oss/people/${id}/$`));
  await expect(page.getByRole("heading", { name: "Hideo Hoshide", exact: true })).toBeVisible();
});

test("Houston and Hostler have military predecessors rather than conflated civilian employers", async ({ page }) => {
  const houston = person("fad29434-a7b2-59bb-9a49-afa37737e7ed");
  expect(houston.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ organization_name_as_found: "Judge Advocate General’s Officer Candidate School",
      relationship_type: "military_assignment", temporal_basis: "explicit_immediate" }),
  ]);
  expect(houston.last_civilian_pre_service).toEqual([
    expect.objectContaining({ organization_name_as_found: "White & Case", relationship_type: "employment",
      start_date: "1939-09", end_date: "1943-02" }),
  ]);
  const hostler = person("37e20e40-9e54-5959-a620-c7adf930279d");
  expect(hostler.immediate_pre_oss_affiliations[0].relationship_type).toBe("military_assignment");
  expect(hostler.other_pre_oss_affiliations[0].relationship_type).toBe("student");
  expect(hostler.last_civilian_pre_service).toEqual([]);
  await page.goto(`./people/${houston.person_id}/`);
  await expect(page.getByText("White & Case", { exact: true }).first()).toBeVisible();
});

test("other affiliations do not become last employers and namesakes stay separate", () => {
  const hottelet = person("8154ab50-9bb5-5da5-83de-ce74a80f897c");
  expect(hottelet.immediate_pre_oss_affiliations).toEqual([]);
  expect(hottelet.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ organization_name_as_found: "United Press", relationship_type: "employment" }),
    expect.objectContaining({ organization_name_as_found: "Office of War Information", temporal_basis: "temporal_relation_uncertain" }),
  ]));
  const jayne = person("628b9721-4794-5939-936b-18a7c70bef1d");
  expect(jayne.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ organization_name_as_found: "Red Cross", relationship_type: "professional_affiliation" }),
  ]);
  const hostie = person("99e7959b-b2dd-51b3-b9bf-8b07fad17cb4");
  expect(hostie.identity_status).toBe("probable");
  expect(hostie.other_pre_oss_affiliations[0].claim_confidence).toBe("medium");
  for (const id of ["248d3503-f925-5e92-85ee-f0f33e54c38e", "071e91ec-5d5f-53a0-8de4-4c4e699dc37c",
    "271e8795-1826-5264-b04d-1e0067e2747a", "8cbe9f46-3422-5e3e-b92c-b083bb538cac"]) {
    const unresolved = person(id);
    expect(unresolved.research_status).toBe("needs_identity_review");
    expect(unresolved.other_pre_oss_affiliations).toEqual([]);
  }
});
