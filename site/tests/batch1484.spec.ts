import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const profiles = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());

test("Tom Stix's Cairo assignment precedes OSS; his volunteer and academic roles are separate", async ({ page }) => {
  const p = profiles().find(p => p.display_name === "Tom Stix")!;
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    relationship_type: "military_assignment", role_title: "U.S. Army officer in Cairo",
    canonical_organization: "U.S. Army Forces in the Middle East", temporal_basis: "explicit_immediate",
  })]);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "American Field Service", relationship_type: "volunteer" }),
    expect.objectContaining({ canonical_organization: "Yale University", relationship_type: "student" }),
    expect.objectContaining({ canonical_organization: "Yale Law School", relationship_type: "student" }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("February 1944");
  const roster = page.getByRole("link", { name: "Unit ME 1: World War II driver roster", exact: true }).first();
  await expect(roster).toBeVisible();
  await expect(roster).toHaveAttribute("href", "https://the-afs-archive.org/grouping/unit-me-1");
});

test("COI correspondence and a dated Navy roster remain qualified without a transfer date", () => {
  const people = profiles();
  const stiver = people.find(p => p.display_name === "Michael L Stiver")!;
  const stockly = people.find(p => p.display_name === "Louise T Stockly")!;
  for (const p of [stiver, stockly]) {
    expect(p.last_civilian_pre_service).toHaveLength(0);
    expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  }
  expect(stiver.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "professional_affiliation", claim_confidence: "medium",
  }));
  expect(stockly.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "military_assignment", claim_confidence: "medium", start_date: null,
    temporal_basis: "temporal_relation_uncertain",
  }));
});
