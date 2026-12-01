import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let people: PersonProfile[] | undefined;
function person(id: string): PersonProfile {
  const found = (people ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
    .find((entry) => entry.person_id === id);
  if (!found) throw new Error(`Missing reviewed profile: ${id}`);
  return found;
}

test("the release distinguishes first source inspections from verified employers", async ({ request }) => {
  const response = await request.get("./data/stats.json");
  expect(response.ok()).toBeTruthy();
  expect(await response.json()).toMatchObject({
    source_rows: 23_978,
    person_entities: 23_933,
    research_attempted_people: 23_933,
    source_inspected_people: 23_933,
    source_inspection_percent: 100,
    verified_employer_people: 781,
  });
});

test("Ward McCabe's FBI evidence does not resolve or transfer the McCabe conflict", async ({ page }) => {
  const ward = person("6b4b6e22-e835-55ae-b7a6-40a112ecb5b7");
  const william = person("d7c03613-c5e1-5938-ba61-e2e48cd4941b");
  expect(ward.research_status).toBe("conflicting_sources");
  expect(william.research_status).toBe("conflicting_sources");
  expect(ward.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Federal Bureau of Investigation", relationship_type: "employment",
  }));
  expect(ward.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(william.other_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${ward.person_id}/`);
  await expect(page.getByRole("heading", { level: 1, name: "Ward McCabe" })).toBeVisible();
  await expect(page.getByRole("link", { name: "Federal Bureau of Investigation", exact: true }).first()).toBeVisible();
  const evidenceSummary = page.getByRole("region", { name: "What the evidence currently supports" });
  await expect(evidenceSummary.getByText(/shared field conflict is explicitly retained/i)).toBeVisible();
});

test("the page 149 findings distinguish student status, a credited role, and the Army pathway", () => {
  const fogg = person("e0cc964b-3c7b-515e-b6f8-7f1081b5c9a0");
  const fodor = person("7f837b0a-599d-53c4-a9d7-01b0da7384ff");
  const flues = person("c550e7cf-96e3-503f-b3e4-e02acdec4de4");
  expect(fogg.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "University of Pennsylvania", relationship_type: "student",
  }));
  expect(fodor.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "Travel guide editor", relationship_type: "professional_affiliation", organization_id: null,
  }));
  expect(flues.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    role_title: "Attorney", employer_name_status: "unnamed",
  }));
  expect(flues.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army Air Forces", relationship_type: "military_assignment",
  }));
});
