import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());
const box = people.filter(p => p.source_records.some(r => r.box === "832"));

function filing(name: string): PersonProfile {
  const matches = box.filter(p => p.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("George White's COI assignment and civilian employer render separately", async ({ page }) => {
  const p = filing("George H White");
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "Office of the Coordinator of Information", relationship_type: "military_assignment",
  })]);
  expect(p.last_civilian_pre_service).toEqual([expect.objectContaining({
    canonical_organization: "Federal Bureau of Narcotics", relationship_type: "employment",
  })]);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })
    .getByRole("heading", { name: "Office of the Coordinator of Information", exact: true })).toBeVisible();
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })
    .getByRole("heading", { name: "Federal Bureau of Narcotics", exact: true })).toBeVisible();
});

test("The early press titles stay qualified and the detective agency is not self-employment", () => {
  const p = filing("George H White");
  expect(p.other_pre_oss_affiliations.filter(a => a.role_title === "Reporter")).toHaveLength(4);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "Private investigator", employer_name_status: "unnamed", relationship_type: "employment",
  }));
  expect(p.claims.some(c => c.claim_confidence === "conflicting" && c.claim_text.includes("Hoover finding aid"))).toBe(true);
});

test("The two John Whites and two unassigned leads remain separate", () => {
  expect(box).toHaveLength(26);
  const both = box.filter(p => p.display_name === "John A White");
  expect(both).toHaveLength(2);
  expect(new Set(both.map(p => p.person_id)).size).toBe(2);
  const ranked = both.find(p => p.source_records.some(r => r.rank_as_indexed === "1/Sgt."));
  expect(ranked?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({ occupation: "actor", end_date: null }));
  expect(both.find(p => p !== ranked)?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    occupation: "boarding-house or lodging-house keeper", end_date: null,
  }));
  for (const name of ["Homer White","Joseph P White"]) expect(filing(name).other_pre_oss_affiliations).toHaveLength(0);
});
