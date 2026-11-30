import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const profiles = () => snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => {
  const found = profiles().find((profile) => profile.person_id === id);
  if (!found) throw new Error(`Missing profile ${id}`);
  return found;
};

test("all printed page 215 lines have a saved first review", () => {
  const cohort = profiles().filter((p) => p.source_records.some((row) => row.pdf_page === 215));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((row) => row.pdf_page === 215))).toHaveLength(46);
  expect(cohort.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("Reeve Hoover's earlier employer and immediate Army assignment remain separate", async ({ page }) => {
  const reeve = person("118c41e5-dd24-5d7a-9d6b-b9978eeccb9a");
  expect(reeve.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ relationship_type: "military_assignment", organization_name_as_found: "Armored School, Fort Knox" }),
  ]);
  expect(reeve.last_civilian_pre_service).toEqual([]);
  expect(reeve.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "employment", organization_name_as_found: "Columbia Title Insurance Co." }),
    expect.objectContaining({ relationship_type: "professional_affiliation", organization_name_as_found: "Clarke, Sinsabaugh & Co." }),
  ]));
  await page.goto(`./people/${reeve.person_id}/`);
  await expect(page.getByText("Armored School, Fort Knox", { exact: true }).first()).toBeVisible();
});

test("Edgar Hoover's two academic employers are separate from his federal assignments", () => {
  const edgar = person("e8f99fa9-7024-50a6-9eac-8d34cce12a1d");
  expect(edgar.immediate_pre_oss_affiliations).toEqual([]);
  expect(edgar.last_civilian_pre_service).toEqual([]);
  const byRole = (role: string) => edgar.other_pre_oss_affiliations
    .filter((item) => item.relationship_type === role).map((item) => item.organization_name_as_found).sort();
  expect(byRole("employment")).toEqual(["Harvard University", "University of Michigan"]);
  expect(byRole("government_assignment")).toEqual(["National Resources Planning Board", "Office of Price Administration"]);
  const john = person("f50c22cb-aa26-5d4b-8bbd-d255fa05f64a");
  expect(john.identity_status).toBe("conflicting");
  expect(john.other_pre_oss_affiliations).toEqual([]);
});

test("student observations are not jobs and alternate spellings do not merge filings", () => {
  const gordon = person("3458c766-2fe7-56be-b959-0cf648dd556f");
  expect(gordon.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ relationship_type: "student", organization_id: null }),
  ]);
  for (const id of [
    "4e2fe475-0007-57af-8a1c-a99dae795a3b", "e4ef4791-df57-5d58-9ad9-aab1efbf47ec",
    "1d0621c4-6548-5874-bf9a-e5be5c46c9d4", "586ef2c4-43c9-5da3-a77b-d97473c7ffab",
    "f9a26aef-92a1-59f8-aa2f-897842077e4f", "a477d9a4-7520-55f5-9245-52a53575a14c",
  ]) {
    const profile = person(id);
    expect(profile.research_status).toBe("needs_identity_review");
    expect(profile.other_pre_oss_affiliations).toEqual([]);
  }
});
