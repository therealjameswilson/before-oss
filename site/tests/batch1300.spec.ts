import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const ids = {
  north: "16415eb2-bb53-592d-9476-1aea8bcf76f7",
  nottoli: "f1caaad5-1498-59a3-beb9-8bc0234e686f",
  metraux: "0c060ee9-da85-5446-94b6-77bc939fd231",
  motraux: "2b4470de-820b-5764-ab28-9b4c71a4f059",
} as const;

const circus = "Ringling Bros. and Barnum & Bailey Combined Shows, Inc.";
const mataf = "Mediterranean Allied Tactical Air Force, A-2 Section";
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

test("Batch 1300 reports exact, separate inspection, affiliation, and employer totals", async ({ request }) => {
  const response = await request.get("./data/stats.json");
  expect(response.ok()).toBeTruthy();
  expect(await response.json()).toMatchObject({
    source_rows: 23_978,
    person_entities: 23_933,
    research_attempted_people: 23_933,
    source_inspected_people: 23_933,
    archival_review_assessed_people: 23_933,
    verified_employer_people: 791,
    verified_affiliation_people: 1_996,
  });
});

test("North's last civilian employer is separate from probable prior naval duty", async ({ page }) => {
  const north = person(ids.north);
  expect(north.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    canonical_organization: circus,
    relationship_type: "employment",
    claim_confidence: "high",
    immediate_pre_oss: false,
  }));
  expect(north.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Naval Reserve",
    relationship_type: "military_assignment",
    temporal_basis: "probable_immediate",
    claim_confidence: "medium",
  }));
  await page.goto(`./people/${ids.north}/`);
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })
    .getByRole("heading", { level: 3, name: circus, exact: true })).toBeVisible();
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })
    .getByRole("heading", { level: 3, name: "United States Naval Reserve", exact: true })).toBeVisible();
});

test("Nottoli's explicitly documented transfer remains military, not civilian employment", async ({ page }) => {
  const nottoli = person(ids.nottoli);
  expect(nottoli.source_records.map((row) => row.indexed_first_name)).toContain("Leroi");
  expect(nottoli.last_civilian_pre_service).toHaveLength(0);
  expect(nottoli.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: mataf,
    organization_name_as_found: "A-2 Section, MATAF",
    relationship_type: "military_assignment",
    temporal_basis: "explicit_immediate",
    claim_confidence: "confirmed",
  }));
  await page.goto(`./people/${ids.nottoli}/`);
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })
    .getByRole("heading", { level: 3, name: mataf, exact: true })).toBeVisible();
});

test("the earlier Métraux and Motraux filing distinction survives the new snapshot", () => {
  expect(person(ids.metraux).other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "National Research Council",
    relationship_type: "employment",
    claim_confidence: "confirmed",
  }));
  expect(person(ids.metraux).immediate_pre_oss_affiliations).toHaveLength(0);
  expect(person(ids.motraux).source_records.map((row) => row.indexed_last_name)).toEqual(["Motraux"]);
  expect(person(ids.motraux).other_pre_oss_affiliations).toHaveLength(0);
});
