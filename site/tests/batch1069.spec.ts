import { expect, test } from "@playwright/test";
import { readPeopleSnapshotText } from "./people-fixture";

type Profile = {
  person_id: string;
  research_status: string;
  source_records: { pdf_page: number }[];
  immediate_pre_oss_affiliations: Record<string, unknown>[];
  last_civilian_pre_service: Record<string, unknown>[];
  other_pre_oss_affiliations: Record<string, unknown>[];
};

let pageRoster: Profile[] | undefined;
const roster = (): Profile[] =>
  pageRoster ??= (JSON.parse(readPeopleSnapshotText()) as Profile[]).filter((person) =>
    person.source_records.some((row) => row.pdf_page === 159));
const person = (id: string) => roster().find((profile) => profile.person_id === id);

test("Page 159 preserves 46 profiles with a saved research disposition", () => {
  const people = roster();
  expect(people).toHaveLength(46);
  expect(new Set(people.map(({ person_id }) => person_id)).size).toBe(46);
  for (const { research_status } of people) {
    expect(["not_started", "in_progress", "candidate_found"]).not.toContain(research_status);
  }
});

test("Gaitz's earlier government role is not a pre-OSS Army posting", async ({ page }) => {
  const id = "4a774434-f386-5f53-a290-07c517a4f094";
  const profile = person(id);
  expect(profile?.immediate_pre_oss_affiliations).toEqual([]);
  expect(profile?.last_civilian_pre_service).toEqual([]);
  expect(profile?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Map Division of the Yugoslav Government", relationship_type: "government_assignment",
  }));
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("Map Division of the Yugoslav Government");
});

test("Gaillaguet's college is not employment and the undated firm stays out of the profile", async ({ page }) => {
  const id = "94bb99bc-c942-5b43-8df1-4c6f91439ad9";
  const profile = person(id);
  expect(profile?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Bryant College", relationship_type: "student",
  }));
  expect(JSON.stringify(profile)).not.toMatch(/Anchin/);
  expect(person("8cffce55-347c-5d45-8f17-3c00f92dcd2e")?.other_pre_oss_affiliations).toEqual([]);
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("Bryant College");
});

test("Distinct occupations and timeline evidence stay out of conflicting or immediate results", () => {
  const conflicted = person("53c6ebae-c8d4-5d06-824c-4303c55e4547");
  expect(conflicted?.research_status).toBe("conflicting_sources");
  expect(conflicted?.other_pre_oss_affiliations).toEqual([]);
  const gale = person("b987ed50-c861-5000-8772-867af91db6e4");
  expect(gale?.immediate_pre_oss_affiliations).toEqual([]);
  expect(gale?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "University of Michigan", relationship_type: "employment",
  }));
});
