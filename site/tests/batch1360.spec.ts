import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const ids = {
  puleo: "df3a0aee-4a10-50c6-a1d5-7a7e7283470d",
  ambiguousPuleo: "3df37b1c-ca06-5aad-a3e4-ae5fd569a04c",
  puccinelli: "70017483-ee7a-5488-9f22-881fede30712",
  provensen: "3cca0106-1caa-58d9-ba9e-650d64dabe13",
  prunier: "e61dd7d9-8823-57ac-aba6-c74da2e7e396",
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

test("Batch 1360 reconciles index, inspected profiles, employers and affiliations", async ({ request }) => {
  const response = await request.get("./data/stats.json");
  expect(response.ok()).toBeTruthy();
  expect(await response.json()).toMatchObject({
    source_rows: 23_978,
    person_entities: 23_932,
    research_attempted_people: 23_932,
    source_inspected_people: 23_932,
    verified_employer_people: 805,
    verified_affiliation_people: 2_095,
    archival_review_assessed_people: 23_932,
    published_claims: 15_879,
  });
});

test("the confirmed Puleo retains separate Army and police roles; the ambiguous filing inherits neither", async ({ page, request }) => {
  const confirmed = person(ids.puleo);
  expect(confirmed.identity_status).toBe("confirmed");
  expect(confirmed.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({
      relationship_type: "military_assignment",
      canonical_organization: "United States Army",
      start_date: "1942-12-03",
      end_date: "1943-01-25",
    }),
  ]);
  expect(confirmed.last_civilian_pre_service).toEqual([
    expect.objectContaining({
      relationship_type: "employment",
      canonical_organization: "Detroit Police Department",
      role_title: "Patrolman",
      claim_confidence: "confirmed",
    }),
  ]);
  const ambiguous = person(ids.ambiguousPuleo);
  expect(ambiguous.identity_status).toBe("ambiguous");
  expect(ambiguous.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(ambiguous.last_civilian_pre_service).toHaveLength(0);
  expect(ambiguous.other_pre_oss_affiliations).toHaveLength(0);

  await page.goto(`./people/${ids.puleo}/`);
  await expect(page.getByRole("heading", { level: 1, name: "Peppino Puleo" })).toBeVisible();
  await expect(page.getByText("Detroit Police Department", { exact: true }).first()).toBeVisible();
  const other = await request.get(`./people/${ids.ambiguousPuleo}/`);
  expect(other.ok()).toBeTruthy();
  expect(await other.text()).not.toContain("Detroit Police Department");
});

test("Puccinelli's elected county office is a civilian predecessor, not his immediate OSS affiliation", () => {
  const profile = person(ids.puccinelli);
  expect(profile.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(profile.last_civilian_pre_service).toEqual([
    expect.objectContaining({
      canonical_organization: "Elko County District Attorney’s Office",
      role_title: "Elected district attorney",
      relationship_type: "government_assignment",
      end_date: null,
    }),
  ]);
});

test("Provensen's animation work stays distinct from her three student affiliations", async ({ request }) => {
  const profile = person(ids.provensen);
  expect(profile.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(profile.last_civilian_pre_service).toHaveLength(0);
  expect(profile.other_pre_oss_affiliations.filter((item) => item.relationship_type === "student")).toHaveLength(3);
  expect(profile.other_pre_oss_affiliations.filter((item) => item.relationship_type === "employment")).toEqual([
    expect.objectContaining({
      canonical_organization: "Walter Lantz Productions",
      organization_name_as_found: "Walter Lantz Studios",
      start_date: "1942",
      end_date: null,
      claim_confidence: "high",
    }),
  ]);
  const route = await request.get(`./people/${ids.provensen}/`);
  expect(route.ok()).toBeTruthy();
  expect(await route.text()).toContain("Walter Lantz Productions");
});

test("Prunier's Army phase has no unsupported end date; Berkeley remains study", () => {
  const profile = person(ids.prunier);
  expect(profile.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({
      relationship_type: "military_assignment",
      canonical_organization: "United States Army",
      end_date: null,
    }),
  ]);
  expect(profile.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "student",
    canonical_organization: "University of California, Berkeley",
  }));
});
