import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const profiles = () => snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => {
  const result = profiles().find((profile) => profile.person_id === id);
  if (!result) throw new Error(`Missing profile ${id}`);
  return result;
};

test("all page 210 source rows have separate saved first reviews", () => {
  const cohort = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 210));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 210))).toHaveLength(46);
  expect(cohort.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("Hodet's two named civilian employers and the unnamed base remain distinct", async ({ page }) => {
  const hodet = person("98b640ea-f12b-5bc6-a370-012c5583d610");
  expect(hodet.immediate_pre_oss_affiliations).toEqual([]);
  expect(hodet.last_civilian_pre_service).toEqual([]);
  expect(hodet.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "United States Census Bureau", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "United States Department of the Interior", relationship_type: "employment" }),
    expect.objectContaining({ employer_name_status: "unnamed", organization_id: null }),
  ]));
  await page.goto(`./people/${hodet.person_id}/`);
  await expect(page.getByRole("link", { name: "Biographic Register of the Department of State, 1950", exact: true }).first())
    .toBeVisible();
});

test("Hobson's trade code is not a second named employer and Hodkinson was a student", () => {
  const hobson = person("f79ae054-e2f2-5728-b5fe-8d2500435683");
  expect(hobson.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "United States Television Manufacturing Corporation", relationship_type: "employment" }),
    expect.objectContaining({ organization_id: null, relationship_type: "unknown" }),
  ]));
  expect(hobson.last_civilian_pre_service).toEqual([]);
  const hodkinson = person("7a6dfb25-311a-5a15-badb-927f1ab93ee7");
  expect(hodkinson.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "University of Detroit", relationship_type: "student" }),
  ]);
});

test("the two Hofer filings and the conflicting Hoberg record inherit no earlier work", () => {
  const hofers = ["21ae6f66-8ac1-5eaa-a422-2fcf7ce2cc1e", "48fbd6bb-b5d3-591f-bc94-845822e67e65"].map(person);
  expect(hofers.every((p) => p.research_status === "needs_identity_review")).toBe(true);
  const hoberg = person("396a2789-8fc4-5508-81c3-af893823998e");
  expect(hoberg.research_status).toBe("conflicting_sources");
  for (const p of [...hofers, hoberg]) expect(p.other_pre_oss_affiliations).toEqual([]);
});
