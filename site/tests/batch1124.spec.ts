import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const profiles = () => snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => {
  const found = profiles().find((p) => p.person_id === id);
  if (!found) throw new Error(`Missing profile ${id}`);
  return found;
};

test("all printed page 214 lines retain saved first reviews", () => {
  const cohort = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 214));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 214))).toHaveLength(46);
  expect(cohort.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("Claire Holt's newspaper work is earlier, not immediate or last civilian", async ({ page }) => {
  const holt = person("c2c7d59e-3fc3-5736-af5b-3ca4deb4bc0e");
  expect(holt.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ relationship_type: "employment", organization_name_as_found: "The New York World" }),
  ]);
  expect(holt.last_civilian_pre_service).toEqual([]);
  expect(holt.immediate_pre_oss_affiliations).toEqual([]);
  await page.goto(`./people/${holt.person_id}/`);
  await expect(page.getByText("The New York World", { exact: true }).first()).toBeVisible();
});

test("nonemployment evidence is separate and candidate employers stay private", () => {
  const holtsman = person("e0f44779-2c3c-5ca9-8e1b-ffdda830a0a3");
  expect(holtsman.immediate_pre_oss_affiliations).toEqual([]);
  expect(holtsman.last_civilian_pre_service).toEqual([]);
  expect(holtsman.other_pre_oss_affiliations.map((a) => a.relationship_type).sort()).toEqual([
    "military_assignment", "professional_affiliation",
  ]);
  for (const id of ["7636fb35-78a1-5a04-9504-db66577e9773", "a4f7b3ba-11dc-5383-9b21-349bbd031cb8"]) {
    const profile = person(id);
    expect(profile.research_status).toBe("needs_identity_review");
    expect(profile.other_pre_oss_affiliations).toEqual([]);
  }
});

test("student and codes do not become named jobs", () => {
  const raymond = person("0fd9043b-a03b-5468-b422-9981450d331f");
  expect(raymond.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ relationship_type: "student", organization_id: null }),
  ]);
  const hillery = person("e51f60a2-c6da-5238-815b-99261d0f98aa");
  expect(hillery.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ relationship_type: "unknown", organization_id: null }),
  ]);
  expect(person("ce5e1d0b-1764-50c9-8270-02ce0d151f0b").other_pre_oss_affiliations).toEqual([]);
});
