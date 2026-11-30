import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let people: PersonProfile[] | undefined;
function profiles() {
  return people ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
}
function find(id: string) {
  const result = profiles().find((profile) => profile.person_id === id);
  if (!result) throw new Error(`Missing profile: ${id}`);
  return result;
}

test("page 234 preserves 46 printed rows on 45 researched profiles, including both Robert H slips", () => {
  const group = profiles().filter((profile) => profile.source_records.some((row) => row.pdf_page === 234));
  expect(group).toHaveLength(45);
  expect(group.flatMap((p) => p.source_records.filter((row) => row.pdf_page === 234))).toHaveLength(46);
  expect(group.every((p) => p.research_attempt_count > 0 &&
    !["not_started", "in_progress", "candidate_found"].includes(p.research_status))).toBe(true);
  const robert = find("78208c94-db6b-5465-9eb2-138473818c10");
  expect(robert.source_records.filter((row) => row.pdf_page === 234).map((row) => row.rank_as_indexed ?? ""))
    .toEqual(expect.arrayContaining(["Pvt", ""]));
  expect(find("27bc05ad-7380-5030-bf75-e481fd382606").display_name).toBe("Haold A Johnston");
  expect(find("64a06f8b-ab11-5269-898f-d1cb79b4ae27").display_name).toBe("Katehryn Johnston");
});

test("the December 1941 clerk and the qualified student observations do not become named employers", async ({ page }) => {
  const clerk = find("48f8fd45-a38a-5823-bb6c-5abcdd89e878");
  expect(clerk.other_pre_oss_affiliations).toMatchObject([{
    occupation: "General office clerk", start_date: "1941-12-16", organization_id: null,
    temporal_basis: "documented_prewar", claim_confidence: "high",
  }]);
  const student = find("96376e90-71c5-549d-aa7b-ea61672d6641");
  expect(student.other_pre_oss_affiliations).toMatchObject([{
    relationship_type: "student", start_date: "1942-11-06", organization_id: null,
    temporal_basis: "temporal_relation_uncertain", claim_confidence: "medium",
  }]);
  for (const p of [clerk, student]) {
    expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(p.last_civilian_pre_service).toHaveLength(0);
  }
  await page.goto(`./people/${clerk.person_id}/`);
  await expect(page.getByText("General office clerk", { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "NARA Compiled Code Lists for the Electronic Army Serial Number Merged File" }).first()).toBeVisible();
});

test("Robert D and William collisions do not acquire the matched Army occupations", () => {
  for (const id of ["e0c2304f-63a9-5f7c-a362-2ddc822c3ea1", "f6f1a149-b2c1-5de7-8ae5-33ac680b8658"]) {
    const p = find(id);
    expect(p.identity_status).toBe("conflicting");
    expect(p.research_status).toBe("conflicting_sources");
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
  }
});

test("the San Francisco business lead, the wartime namesakes, and the printed officer fields remain held", () => {
  for (const id of [
    "b48fefea-3a0c-5e56-8ec9-0ad281c05e32", // Reynold, Transport Motor lead
    "0f352be4-2bab-5107-a0c5-2f64e6eec9b0", // Vernon A, Bataan namesake
    "68a752fc-0cdd-5255-97c9-2c59b598b7b6", // William W, 509th distinct
    "6219d9d7-b3ce-5a95-8526-6c5d1ec65b3d", // Captain Trois
  ]) {
    const p = find(id);
    expect(p.research_status).toBe("needs_identity_review");
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
    expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  }
});
