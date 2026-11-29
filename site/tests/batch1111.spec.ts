import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let data: PersonProfile[] | undefined;
const people = () => data ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];

function person(id: string) {
  const value = people().find((p) => p.person_id === id);
  if (!value) throw new Error(`Missing profile ${id}`);
  return value;
}

test("Page 201 preserves 46 rows and records first reviews for 45 people", () => {
  const profiles = people().filter((p) => p.source_records.some((r) => r.pdf_page === 201));
  expect(profiles).toHaveLength(45);
  expect(profiles.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 201))).toHaveLength(46);
  expect(profiles.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("The dated Gloucester job belongs only to the filing with the middle initial", async ({ page }) => {
  const initialed = person("0e5885d6-e311-5dc8-9bc9-8aafa58f467f");
  const other = person("185f5d8b-7324-513a-b4dd-53bc334bddf7");
  expect(initialed.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    relationship_type: "employment", canonical_organization: "City of Gloucester",
  })]);
  expect(initialed.immediate_pre_oss_affiliations).toEqual([]);
  expect(initialed.last_civilian_pre_service).toEqual([]);
  expect(other.other_pre_oss_affiliations).toEqual([]);
  expect(other.research_status).toBe("needs_identity_review");
  expect(initialed.possible_duplicate_group).toBeTruthy();
  expect(initialed.possible_duplicate_group).toBe(other.possible_duplicate_group);
  await page.goto(`./people/${initialed.person_id}/`);
  await expect(page.locator("main")).toContainText(/secretary to the mayor/i);
  await expect(page.getByRole("link", { name: /Gloucester .*City Directory/i }).first()).toBeVisible();
  await page.goto(`./people/${other.person_id}/`);
  await expect(page.locator("main")).not.toContainText(/secretary to the mayor/i);
});

test("Heckscher's employment and Hector's student affiliations stay distinct", () => {
  const heckscher = person("5e1acbd8-20b2-52e9-b5f5-90de16cde2e9");
  expect(heckscher.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "employment", canonical_organization: "Yale University" }),
    expect.objectContaining({ relationship_type: "government_assignment", canonical_organization: "Office of the Coordinator of Information" }),
  ]));
  const hector = person("a27e3490-db51-57c2-9ace-009eeeadffb7");
  expect(hector.other_pre_oss_affiliations).toHaveLength(2);
  expect(hector.other_pre_oss_affiliations.every((a) => a.relationship_type === "student")).toBe(true);
  expect(hector.last_civilian_pre_service).toEqual([]);
});

test("Heintzelman's affiliations are not civilian jobs and Heineman remains qualified", () => {
  const huber = person("1a2a284a-2446-5e7e-8f26-8a98e9d5f9fe");
  expect(new Set(huber.other_pre_oss_affiliations.map((a) => a.relationship_type)))
    .toEqual(new Set(["student", "military_assignment"]));
  expect(huber.last_civilian_pre_service).toEqual([]);
  const erma = person("57925d3f-ec22-5b67-a59c-0e6d455e7e39");
  expect(erma.other_pre_oss_affiliations).toEqual([]);
  expect(erma.research_status).toBe("needs_identity_review");
  expect(erma.claims).toEqual(expect.arrayContaining([
    expect.objectContaining({ publication_status: "publish_qualified", claim_confidence: "medium" }),
  ]));
});
