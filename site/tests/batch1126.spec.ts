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

test("every printed page 216 line has a saved first review", () => {
  const cohort = profiles().filter((p) => p.source_records.some((row) => row.pdf_page === 216));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((row) => row.pdf_page === 216))).toHaveLength(46);
  expect(cohort.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("Samuel H. Horton's documented FBI transition does not propagate to abbreviated filings", async ({ page }) => {
  const samuel = person("7ac1aba1-4a0f-5254-9967-38eb66b993a4");
  expect(samuel.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({
      organization_name_as_found: "Federal Bureau of Investigation",
      relationship_type: "government_assignment",
      temporal_basis: "explicit_immediate",
      end_date: "1944-12-17",
    }),
  ]);
  expect(samuel.last_civilian_pre_service).toEqual([]);
  for (const id of ["96aaf425-6c1b-517b-b470-cbf5bf1b7694", "530de3ca-b2df-53f9-b126-7d0a446b18d5"]) {
    const abbreviated = person(id);
    expect(abbreviated.research_status).toBe("needs_identity_review");
    expect(abbreviated.immediate_pre_oss_affiliations).toEqual([]);
    expect(abbreviated.other_pre_oss_affiliations).toEqual([]);
  }
  await page.goto(`./people/${samuel.person_id}/`);
  await expect(page.getByText("Federal Bureau of Investigation", { exact: true }).first()).toBeVisible();
});

test("Horrigan and Hortos retain bounded government and military evidence", () => {
  const horrigan = person("daaa8f0f-67d2-5f23-83b8-abe87a051fb6");
  const hortos = person("52c115db-4133-5cc2-b357-fc11068bcc93");
  expect(horrigan.immediate_pre_oss_affiliations).toEqual([]);
  expect(horrigan.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ relationship_type: "government_assignment", organization_name_as_found: "COI Service Command" }),
  ]);
  expect(hortos.immediate_pre_oss_affiliations).toEqual([]);
  expect(hortos.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ relationship_type: "military_assignment", claim_confidence: "medium", temporal_basis: "probable_immediate" }),
  ]);
});

test("unlinked civilian and education leads stay private; a code is not an employer", () => {
  for (const id of ["9f563005-6a79-543c-896c-d1998ad57b8f", "5b5a58df-5dda-5a8e-85b5-dde6ad54f7d6", "18956006-4bf2-5ca9-b20b-77829b19f832"]) {
    const profile = person(id);
    expect(profile.research_status).toBe("needs_identity_review");
    expect(profile.other_pre_oss_affiliations).toEqual([]);
  }
  const cook = person("5073e32d-af9b-545c-8308-428adcd3b6b6");
  expect(cook.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ relationship_type: "unknown", organization_id: null, start_date: "1943-02-05" }),
  ]);
});
