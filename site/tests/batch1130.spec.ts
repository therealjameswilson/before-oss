import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let people: PersonProfile[] | undefined;
const profiles = () => people ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
function person(id: string) {
  const profile = profiles().find((row) => row.person_id === id);
  if (!profile) throw new Error(`Missing person: ${id}`);
  return profile;
}

test("every printed row on page 220 has a saved first review", () => {
  const group = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 220));
  expect(group.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 220))).toHaveLength(46);
  expect(group.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("the confirmed Army transfer belongs to Hugh S. Gary, not the separate Gary Hugo filing", async ({ page }) => {
  const gary = person("35c2550c-a316-5771-a943-98eb37c21803");
  const hugo = person("98c8ce77-78b8-53dd-8e98-aa617cf06585");
  expect(gary.possible_duplicate_group).toBeTruthy();
  expect(hugo.possible_duplicate_group).toBe(gary.possible_duplicate_group);
  expect(gary.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    relationship_type: "military_assignment", temporal_basis: "explicit_immediate", claim_confidence: "confirmed",
  })]);
  expect(gary.last_civilian_pre_service).toEqual([]);
  expect(gary.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    role_title: "Department-store floor manager", organization_id: null, employer_name_status: "unnamed",
  })]);
  expect(hugo.immediate_pre_oss_affiliations).toEqual([]);
  expect(hugo.other_pre_oss_affiliations).toEqual([]);
  await page.goto(`./people/${gary.person_id}/`);
  await expect(page.getByRole("link", { name: /102nd Infantry Division/ }).first()).toBeVisible();
  await expect(page.getByText(/Office of Strategic Services board interviews, Allied Armies in Italy/).first()).toBeVisible();
});

test("the Hughes filings remain separate and the similar name does not inherit a career", () => {
  const henry = person("8a1a80b4-fa84-58eb-846a-41eecb463c1e");
  const stuart = person("3afb0ff0-6fae-57d7-812e-3a6143a4db19");
  expect(henry.possible_duplicate_group).toBeTruthy();
  expect(stuart.possible_duplicate_group).toBe(henry.possible_duplicate_group);
  expect(henry.source_records).toHaveLength(1);
  expect(stuart.source_records).toHaveLength(1);
  expect(henry.research_status).toBe("needs_identity_review");
  expect(henry.other_pre_oss_affiliations).toEqual([]);
});

test("Hughling's documented aircrew assignment is not a confirmed OSS predecessor", async ({ page }) => {
  const profile = person("fe4a6dfc-956c-5f09-bcf4-0bf787ee5cf3");
  expect(profile.immediate_pre_oss_affiliations).toEqual([]);
  expect(profile.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    role_title: "Co-pilot", claim_confidence: "medium", temporal_basis: "temporal_relation_uncertain",
  })]);
  await page.goto(`./people/${profile.person_id}/`);
  await expect(page.getByRole("link", { name: /376th Bombardment Group/ }).first()).toBeVisible();
});
