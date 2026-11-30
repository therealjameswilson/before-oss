import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let people: PersonProfile[] | undefined;
function profiles() {
  return people ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
}
function find(id: string) {
  const entry = profiles().find((person) => person.person_id === id);
  if (!entry) throw new Error(`Missing profile: ${id}`);
  return entry;
}

test("page 230 preserves all 46 entries, first reviews, and distinct source names", () => {
  const group = profiles().flatMap((person) => person.source_records
    .filter((row) => row.pdf_page === 230).map(() => person));
  expect(group).toHaveLength(46);
  expect(group.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
  expect(find("d743e5c1-1803-5a19-a1d5-386ef1233695").display_name).toBe("Dorothyy Jennings");
  expect(find("f0792247-2d77-50c2-a954-11c501032bdf").display_name).toBe("William Jennings");
  expect(find("5e9f40ec-d324-5ab8-aecd-1dea806d7fe6").display_name).toBe("William R Jennings");
});

test("Major Jenkins's likely predecessor is active reserve service, not a civilian employer", async ({ page }) => {
  const person = find("bce7f65a-8fcb-51b7-bab2-a3435dc256f2");
  expect(person.personnel_category).toBe("commissioned_marine_corps_officer");
  expect(person.commissioned_officer).toBe(true);
  expect(person.immediate_pre_oss_affiliations).toMatchObject([{
    role_title: "Marine reserve captain recalled to active duty", relationship_type: "military_assignment",
    temporal_basis: "probable_immediate", claim_confidence: "medium",
  }]);
  expect(person.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByText("Marine reserve captain recalled to active duty", { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "Transforming Prince William Forest Park into Military Camps" }).first()).toBeVisible();
});

test("Army civilian observations do not become named employers or an OSS predecessor", () => {
  const observations = [
    ["3b1cfa33-bed8-543f-872e-9811ade86e68", "Messenger, errand worker, or office assistant"],
    ["facd4878-4399-5966-8e70-d9e103be61b4", "Wholesale manager"],
    ["d4dc6a61-9f63-5026-99e2-d3eb2c5190fd", "Photographer"],
  ];
  for (const [id, occupation] of observations) {
    const person = find(id);
    expect(person.other_pre_oss_affiliations).toMatchObject([{
      occupation, organization_id: null, claim_confidence: "medium", temporal_basis: "temporal_relation_uncertain",
    }]);
    expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(person.last_civilian_pre_service).toHaveLength(0);
  }
});

test("protected-field and exact-name collisions do not become public occupation claims", () => {
  const conflict = find("72c7ff48-9216-5ab8-a0a1-b6f42462b33b");
  expect(conflict.identity_status).toBe("conflicting");
  expect(conflict.other_pre_oss_affiliations).toHaveLength(0);
  for (const id of [
    "b3ab86cc-3055-5b66-a854-559a7dda3858", // William A Jenks
    "0c71111e-ea4a-5b85-b3d3-938b5425eb77", // John F Jennings
  ]) {
    const row = find(id);
    expect(row.research_status).toBe("needs_identity_review");
    expect(row.other_pre_oss_affiliations).toHaveLength(0);
  }
});

test("truck farming and student status remain separate from later same-name careers", () => {
  const farmer = find("fd19c53b-fe6f-576f-9885-17a482c9377c");
  expect(farmer.other_pre_oss_affiliations).toMatchObject([{
    occupation: "Truck farmer", start_date: "1940-09-16", temporal_basis: "documented_prewar", organization_id: null,
  }]);
  const student = find("c664d82b-0efc-5558-848b-b3caeddae726");
  expect(student.other_pre_oss_affiliations).toMatchObject([{
    relationship_type: "student", organization_id: null, claim_confidence: "medium",
  }]);
  expect(find("4d008854-39f0-590b-9aee-f803b8289395").other_pre_oss_affiliations).toHaveLength(0);
});
