import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());
const box = people.filter(p => p.source_records.some(r => r.box === "830"));

function filing(name: string): PersonProfile {
  const matches = box.filter(p => p.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Box 830 publishes every separate filing and no borrowed affiliations", () => {
  expect(box).toHaveLength(26);
  for (const name of ["Arthur Whitaker", "Lafayette Whisonant", "William C Wheeler",
    "William J Wheeler", "William M Wheeler Jr."]) {
    const p = filing(name);
    expect(p.identity_status).toBe("unresolved");
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
  }
});

test("Army intake categories do not become a work date or employer", () => {
  for (const name of ["Dick W Whipple", "Marcel J.A. Whipple"]) {
    const p = filing(name);
    expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(p.last_civilian_pre_service).toHaveLength(0);
    expect(p.other_pre_oss_affiliations).toEqual([expect.objectContaining({
      relationship_type: "unknown", temporal_basis: "temporal_relation_uncertain", end_date: null,
    })]);
  }
});

test("Whicher's direct profile distinguishes earlier school from his planned Army posting", async ({ page }) => {
  const p = filing("Theodore M Whicher");
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({
      relationship_type: "student", temporal_basis: "temporal_relation_uncertain", end_date: null,
    }),
    expect.objectContaining({ relationship_type: "military_assignment", temporal_basis: "temporal_relation_uncertain" }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("heading", { level: 1, name: "Theodore M Whicher" })).toBeVisible();
  await expect(page.getByText("No reliable pre-OSS employer has yet been identified", { exact: false })).toBeVisible();
});
