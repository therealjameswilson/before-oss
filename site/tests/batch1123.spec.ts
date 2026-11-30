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

test("all printed page 213 lines retain saved first reviews", () => {
  const cohort = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 213));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 213))).toHaveLength(46);
  expect(cohort.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("coded Army occupation is not a named employer or immediate assignment", async ({ page }) => {
  const hollifield = person("58675ae7-45e4-553f-9dd0-c85533e4995f");
  expect(hollifield.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ relationship_type: "unknown", organization_id: null, start_date: "1942-04-16" }),
  ]);
  expect(hollifield.last_civilian_pre_service).toEqual([]);
  expect(hollifield.immediate_pre_oss_affiliations).toEqual([]);
  await page.goto(`./people/${hollifield.person_id}/`);
  await expect(page.getByText("Semiskilled construction occupation, not elsewhere classified", {exact: false}).first()).toBeVisible();
});

test("the Pauline pair, the Norbert pair, and the UNC candidate stay separate", () => {
  const held = [
    "67f4a576-c8d1-5803-873b-4fd38dd6b516", "2f751ec6-6e8d-5748-ac2b-6b2f9d88b85b",
    "ad54f3f4-1f70-586f-84d8-4da2d083d3d2", "7c14e6eb-40a8-5e3c-9477-726ccb8163db",
    "297aa58a-ff20-5c0b-ab7d-a736453b2a02",
  ].map(person);
  expect(new Set(held.map((p) => p.person_id)).size).toBe(5);
  for (const entry of held) {
    expect(entry.research_status).toBe("needs_identity_review");
    expect(entry.other_pre_oss_affiliations).toEqual([]);
  }
});
