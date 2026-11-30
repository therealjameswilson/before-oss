import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
function profiles() {
  return snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
}
function find(id: string) {
  const profile = profiles().find((p) => p.person_id === id);
  if (!profile) throw new Error(`Missing profile: ${id}`);
  return profile;
}

test("page 238 is fully reviewed without losing the printed rows", () => {
  const group = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 238));
  expect(group).toHaveLength(46);
  expect(group.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 238))).toHaveLength(46);
  expect(group.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
  const jurtz = find("bc16b761-de69-5849-8ec5-57f5e355c606");
  expect(jurtz.source_records.find((r) => r.pdf_page === 238)?.box).toBe("424");
});

test("Juncker's sawmill and estate are distinct from his qualified SOE posting", async ({ page }) => {
  const profile = find("761a9a43-2e0a-5dcb-8e08-50d140bcff41");
  expect(profile.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(profile.last_civilian_pre_service).toHaveLength(0);
  expect(profile.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "A/S Junckers Savværk", relationship_type: "employment", start_date: "1932", end_date: "1938" }),
    expect.objectContaining({ canonical_organization: "Overgård", relationship_type: "self_employment" }),
    expect.objectContaining({ canonical_organization: "Special Operations Executive", temporal_basis: "temporal_relation_uncertain", publication_status: "publish_qualified" }),
  ]));
  await page.goto(`./people/${profile.person_id}/`);
  await expect(page.getByRole("link", { name: "A/S Junckers Savværk", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: /Kortfattet biografi/ }).first()).toBeVisible();
});

test("Mark Kahn's Army interlude and John Kachiroubas's wartime listing cannot become pre-OSS jobs", async ({ page }) => {
  const kahn = find("78dd811c-df8a-596f-b91e-e12518aa3ca8");
  expect(kahn.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(kahn.other_pre_oss_affiliations.map((a) => a.relationship_type)).toEqual(["student"]);
  expect(kahn.claims.some((claim) => claim.claim_text.includes("after his first OSS stint"))).toBe(true);
  const john = find("940449c0-876b-5a86-b918-c3fa2c7a3e26");
  expect(john.other_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${john.person_id}/`);
  await expect(page.getByRole("link", { name: /Athens personnel list of 1 January 1945/ }).first()).toBeVisible();
});

test("fellowship sponsors, students, and unresolved same-name leads do not become employers", () => {
  const junker = find("b2c01c58-475a-59f5-862c-6760b8fdbfa5");
  expect(junker.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "General Education Board", relationship_type: "professional_affiliation" }),
    expect.objectContaining({ canonical_organization: "University of California, Berkeley", relationship_type: "student" }),
  ]));
  expect(junker.other_pre_oss_affiliations.some((a) => a.relationship_type === "employment")).toBe(false);
  for (const id of ["fdc21d73-5441-5ad0-9170-b8be6bdbc216", "c8b1e1e1-f61c-51dd-93e6-bfab143e1e80"]) {
    const held = find(id);
    expect(held.research_status).toBe("needs_identity_review");
    expect(held.other_pre_oss_affiliations).toHaveLength(0);
    expect(held.immediate_pre_oss_affiliations).toHaveLength(0);
  }
});
