import { expect, test } from "@playwright/test";
import { readPeopleSnapshotText } from "./people-fixture";

type Affiliation = Record<string, unknown>;
type Profile = {
  person_id: string;
  research_status: string;
  source_records: { pdf_page: number }[];
  immediate_pre_oss_affiliations: Affiliation[];
  last_civilian_pre_service: Affiliation[];
  other_pre_oss_affiliations: Affiliation[];
};

let people: Profile[] | undefined;
const profiles = () => people ??= JSON.parse(readPeopleSnapshotText()) as Profile[];
const person = (id: string) => profiles().find((p) => p.person_id === id);

test("Page 160 keeps 46 source rows across 45 reviewed profiles", () => {
  const roster = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 160));
  expect(roster).toHaveLength(45);
  expect(roster.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 160))).toHaveLength(46);
  for (const { research_status } of roster) {
    expect(["not_started", "in_progress", "candidate_found"]).not.toContain(research_status);
  }
});

test("Gallo has a confirmed occupation and separate military affiliation", async ({ page }) => {
  const id = "27a09ed7-f2a8-584e-b2f4-2608c6ad4ebe";
  const profile = person(id);
  expect(profile?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army", relationship_type: "military_assignment",
  }));
  expect(profile?.last_civilian_pre_service).toEqual([]);
  expect(profile?.immediate_pre_oss_affiliations).toEqual([]);
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText(/worked as a waiter/);
  await expect(page.locator("main")).toContainText("Physical PDF p. 28, item CXXVII");
});

test("Galleani's earlier named paper is distinct from his last civilian workplace", async ({ page }) => {
  const id = "c48cb789-4c4e-5c6b-94dc-8ad425ea9621";
  const profile = person(id);
  expect(profile?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "La Stampa Libera", relationship_type: "employment",
  }));
  expect(profile?.last_civilian_pre_service).toHaveLength(1);
  expect(JSON.stringify(profile?.last_civilian_pre_service)).not.toContain('"canonical_organization":"La Stampa Libera"');
  expect(person("0a33cd56-6f84-5584-8be2-81d3796e1d5e")?.other_pre_oss_affiliations).toEqual([]);
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("La Stampa Libera");
  await expect(page.locator("main")).toContainText("Unnamed New York anti-Fascist newspaper");
});

test("The shared Gallagin and Galligan identifier carries no assigned role", () => {
  for (const id of ["3fa4d34d-6fb4-58e6-9647-0aa4a24a4e99", "9ba1a015-c88d-5cf7-bc6d-b106adf37013"]) {
    expect(person(id)?.research_status).toBe("needs_identity_review");
    expect(person(id)?.other_pre_oss_affiliations).toEqual([]);
  }
});
