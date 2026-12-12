import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());
const box = people.filter(p => p.source_records.some(r => r.box === "833"));

function filing(name: string): PersonProfile {
  const matches = box.filter(p => p.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Namesake employers and duplicate spellings do not become published facts", async ({ page }) => {
  expect(box).toHaveLength(32);
  expect(filing("Flody C Whitlow").person_id).not.toBe(filing("Floyd C Whitlow").person_id);
  for (const name of ["Peregrine White", "Fred Whiteing", "Ralph E Whitecotton"]) {
    const p = filing(name);
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
    expect(p.claims.some(c => c.publication_status === "withheld_low_confidence")).toBe(false);
  }
  await page.goto(`./people/${filing("Fred Whiteing").person_id}/`);
  await expect(page.getByRole("heading", { level: 1, name: "Fred Whiteing" })).toBeVisible();
  await expect(page.getByText("No reliable pre-OSS employer has yet been identified", { exact: false })).toBeVisible();
});

test("Whitelaw's student and committee roles remain distinct and do not date separation", () => {
  const p = filing("Jordan M Whitelaw");
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Phillips Academy", relationship_type: "student", end_date: null }),
    expect.objectContaining({ canonical_organization: "Lowell House Musical Society", relationship_type: "professional_affiliation", end_date: null }),
  ]));
});

test("Reserve intake gives an occupational observation, not a named employer", () => {
  for (const name of ["Norman White","Wilbur C White"]) {
    const p = filing(name);
    expect(p.last_civilian_pre_service).toHaveLength(0);
    expect(p.other_pre_oss_affiliations).toEqual([expect.objectContaining({
      relationship_type: "unknown", end_date: null, temporal_basis: "temporal_relation_uncertain",
    })]);
  }
});
