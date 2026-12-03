import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const ids = {
  papurt: "88de4be2-b6c6-5025-836a-0297f16642d9",
  pappas: "63986759-1000-5747-849c-bceafe0c8262",
  pantaleoni: "5ed02812-53c1-5d56-8ef8-e8b54eb7280a",
  papajani: "99413406-0145-5d51-8c8c-a3b284e23491",
  papazoglou: "e763ef0c-1dee-57c2-9d7c-092f0e7d1fda",
} as const;

let people: Map<string, PersonProfile> | undefined;
function person(id: string): PersonProfile {
  people ??= new Map(
    (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
      .map((profile) => [profile.person_id, profile]),
  );
  const profile = people.get(id);
  if (!profile) throw new Error(`Missing reviewed profile: ${id}`);
  return profile;
}

test("Batch 1320 keeps index, source-inspection and employer coverage distinct", async ({ request }) => {
  const response = await request.get("./data/stats.json");
  expect(response.ok()).toBeTruthy();
  expect(await response.json()).toMatchObject({
    source_rows: 23_978,
    person_entities: 23_933,
    research_attempted_people: 23_933,
    source_inspected_people: 23_933,
    verified_employer_people: 798,
    verified_affiliation_people: 2_036,
    archival_review_assessed_people: 23_933,
    published_claims: 15_113,
  });
});

test("Papurt's degree and his latest documented employer remain distinct", async ({ page }) => {
  const papurt = person(ids.papurt);
  expect(papurt.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(papurt.last_civilian_pre_service).toHaveLength(0);
  expect(papurt.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "student", organization_name_as_found: "The Ohio State University" }),
    expect.objectContaining({ relationship_type: "employment", organization_name_as_found: "Pride of Judea Children's Home" }),
  ]));
  await page.goto(`./people/${ids.papurt}/`);
  await expect(page.getByRole("heading", { level: 1, name: "Maxwell J Papurt" })).toBeVisible();
});

test("the prior officer corrections survive projection into the public release", async ({ request }) => {
  const pantaleoni = person(ids.pantaleoni);
  expect(pantaleoni.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "White & Case", relationship_type: "employment", immediate_pre_oss: false,
  }));
  expect(person(ids.papajani).personnel_category).toBe("commissioned_naval_officer");
  const papazoglou = person(ids.papazoglou);
  expect(papazoglou.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ organization_name_as_found: "Regular Army, Infantry", claim_confidence: "confirmed" }),
  ]);
  const response = await request.get(`./people/${ids.pappas}/`);
  expect(response.ok()).toBeTruthy();
  expect(await response.text()).toContain("Morris High School");
});
