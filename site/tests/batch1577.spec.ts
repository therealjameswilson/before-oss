import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const box = (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.box === "839"));

function filing(name: string): PersonProfile {
  const found = box.filter(p => p.display_name === name);
  expect(found).toHaveLength(1);
  return found[0];
}

test("Garland Williams has separate civilian employer, War Department and COI phases", async ({ page }) => {
  expect(box).toHaveLength(22);
  const p = filing("Garland H Williams");
  expect(p.commissioned_officer).toBe(true);
  expect(p.source_records.find(r => r.box === "839")?.rank_as_indexed ?? "").toBe("");
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    organization_name_as_found: "Coordinator of Information", relationship_type: "government_assignment", end_date: null,
  })]);
  expect(p.last_civilian_pre_service).toEqual([expect.objectContaining({
    canonical_organization: "Federal Bureau of Narcotics", relationship_type: "employment", end_date: null,
  })]);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([expect.objectContaining({
    organization_name_as_found: "War Department", relationship_type: "military_assignment",
  })]));
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("heading", { name: "Evidence conflicts" })).toBeVisible();
  await expect(page.getByRole("link", { name: "Official Register of the United States, 1940" }).first()).toBeVisible();
});

test("Howard employment overlaps OSS work without turning fellowship into employment", async ({ page }) => {
  const eric = filing("Eric Williams");
  const other = filing("Eric J Williams");
  expect(other.person_id).not.toBe(eric.person_id);
  expect(other.other_pre_oss_affiliations).toHaveLength(0);
  expect(eric.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(eric.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Howard University", relationship_type: "employment", end_date: "1948" }),
    expect.objectContaining({ canonical_organization: "Julius Rosenwald Fund", relationship_type: "professional_affiliation" }),
    expect.objectContaining({ canonical_organization: "University of Oxford", relationship_type: "student" }),
  ]));
  expect((await page.goto(`./people/${eric.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "List of Julius Rosenwald Fund Fellowship Awards, 1940" }).first()).toBeVisible();
});
