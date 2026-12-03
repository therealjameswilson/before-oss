import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const ids = {
  metraux: "0c060ee9-da85-5446-94b6-77bc939fd231",
  motraux: "2b4470de-820b-5764-ab28-9b4c71a4f059",
  motola: "8ebb4ef1-4ef5-5069-8d31-4f99974868d4",
  haseley: "dc32cf2b-0c67-5582-ad5d-0a99a9966d7e",
  napoletano: "ad8d9214-d43c-5a07-8376-989dfa147118",
  stapleton: "859580c6-0048-552b-977c-e2eb454221cf",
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

test("release totals distinguish inspection, verified employment, and affiliation", async ({ request }) => {
  const result = await request.get("./data/stats.json");
  expect(result.ok()).toBeTruthy();
  expect(await result.json()).toMatchObject({
    source_rows: 23_978,
    person_entities: 23_933,
    research_attempted_people: 23_933,
    source_inspected_people: 23_933,
    archival_review_assessed_people: 23_933,
    verified_employer_people: 788,
    verified_affiliation_people: 1_968,
  });
});

test("the Métraux correction preserves prior work and education without asserting an OSS handoff", async ({ page }) => {
  const metraux = person(ids.metraux);
  const motraux = person(ids.motraux);
  expect(metraux.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(metraux.last_civilian_pre_service).toHaveLength(0);
  expect(metraux.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "National Research Council",
    relationship_type: "employment",
    claim_confidence: "confirmed",
    temporal_basis: "probable_immediate",
  }));
  expect(metraux.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Vassar College",
    relationship_type: "student",
  }));
  expect(motraux.source_records.map((row) => row.indexed_last_name)).toEqual(["Motraux"]);
  expect(motraux.research_status).toBe("needs_identity_review");
  expect(motraux.other_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${ids.metraux}/`);
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  await expect(immediate.getByText("No reviewed claim currently meets the publication threshold.")).toBeVisible();
  await expect(earlier.getByText("Research assistant", { exact: true })).toBeVisible();
});

test("the Corsica findings distinguish Motola's Army history from civilian employment", async ({ page }) => {
  const motola = person(ids.motola);
  expect(motola.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army",
    relationship_type: "military_assignment",
    end_date: "1943-08",
  }));
  expect(motola.last_civilian_pre_service).toHaveLength(0);
  expect(motola.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "Office machine operator (Army civilian category)",
    organization_id: null,
  }));
  for (const [id, employer] of [
    [ids.haseley, "Hearst newspapers"],
    [ids.napoletano, "United States Employment Service"],
    [ids.stapleton, "Clerk of the Courts of Detroit"],
  ]) {
    expect(person(id).other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
      canonical_organization: employer,
      relationship_type: "employment",
    }));
  }
  await page.goto(`./people/${ids.motola}/`);
  await expect(page.getByRole("heading", { level: 1, name: "Mario V Motola" })).toBeVisible();
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })
    .getByRole("heading", { level: 3, name: "United States Army" })).toBeVisible();
});
