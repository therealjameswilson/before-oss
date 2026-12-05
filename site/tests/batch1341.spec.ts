import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const ids = {
  pignatelli: "96ae9209-72b9-5a07-a49f-55513004edb8",
  pilert: "acc3f0d0-ff2f-57ed-9ff8-7569823ffb7e",
  pietsch: "01e210c8-374a-5564-b330-5aecbd56e0b3",
  unnumberedPietsch: "a9b80f7f-8285-5170-8106-8ee19150f6fd",
} as const;

let profiles: Map<string, PersonProfile> | undefined;
function person(id: string): PersonProfile {
  profiles ??= new Map(
    (JSON.parse(readPeopleSnapshotText()) as PersonProfile[]).map(
      (profile) => [profile.person_id, profile],
    ),
  );
  const profile = profiles.get(id);
  if (!profile) throw new Error(`Missing reviewed profile: ${id}`);
  return profile;
}

test("Batch 1341 reconciles public index, research and employer counts", async ({ request }) => {
  const response = await request.get("./data/stats.json");
  expect(response.ok()).toBeTruthy();
  expect(await response.json()).toMatchObject({
    source_rows: 23_978,
    person_entities: 23_932,
    research_attempted_people: 23_932,
    source_inspected_people: 23_932,
    verified_employer_people: 800,
    verified_affiliation_people: 2_055,
    archival_review_assessed_people: 23_932,
    published_claims: 15_498,
  });
});

test("Pignatelli's confirmed employers are earlier roles, not immediate predecessors", async ({ page }) => {
  const profile = person(ids.pignatelli);
  expect(profile.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(profile.last_civilian_pre_service).toHaveLength(0);
  expect(profile.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({
      organization_name_as_found: "R. Hoe and Company",
      relationship_type: "employment",
      claim_confidence: "confirmed",
    }),
    expect.objectContaining({
      organization_name_as_found: "G. M. P. Murphy and Company",
      relationship_type: "employment",
      claim_confidence: "confirmed",
    }),
  ]));
  await page.goto(`./people/${ids.pignatelli}/`);
  await expect(page.getByRole("heading", { level: 1, name: "Guido Pignatelli" })).toBeVisible();
  await expect(page.getByText("R. Hoe and Company", { exact: true })).toBeVisible();
});

test("Pilert stays occupation-only and the unnumbered Pietsch keeps no attributed history", async ({ request }) => {
  const pilert = person(ids.pilert);
  expect(pilert.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "Canned-food broker",
    relationship_type: "unknown",
    organization_name_as_found: null,
  }));
  const pietsch = person(ids.pietsch);
  expect(pietsch.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    organization_name_as_found: "U.S. Military Academy at West Point",
    relationship_type: "student",
    claim_confidence: "confirmed",
  }));
  expect(person(ids.unnumberedPietsch).other_pre_oss_affiliations).toHaveLength(0);
  const route = await request.get(`./people/${ids.pilert}/`);
  expect(route.ok()).toBeTruthy();
  expect(await route.text()).toContain("Canned-food broker");
});
