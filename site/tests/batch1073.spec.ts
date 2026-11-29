import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let people: PersonProfile[] | undefined;
const profiles = () => people ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => profiles().find((p) => p.person_id === id);

test("All 46 printed rows on page 163 remain present with a saved outcome", () => {
  const roster = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 163));
  expect(roster).toHaveLength(46);
  expect(roster.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 163))).toHaveLength(46);
  for (const { research_status } of roster) {
    expect(["not_started", "in_progress", "candidate_found"]).not.toContain(research_status);
  }
});

test("The Gary/Garry lead is qualified and no shared Army occupation was assigned", async ({ page }) => {
  const id = "35c2550c-a316-5771-a943-98eb37c21803";
  const profile = person(id);
  expect(profile?.identity_status).toBe("probable");
  expect(profile?.other_pre_oss_affiliations).toEqual([]);
  expect(profile?.claims).toContainEqual(expect.objectContaining({
    claim_type: "identity", publication_status: "publish_qualified",
    claim_text: expect.stringContaining("Hugh S. Garry"),
  }));
  await page.goto(`./people/${id}/`);
  await expect(page.locator('section[aria-labelledby="evidence"]')).toContainText("plausible, not confirmed");
});

test("Gaul's fellowship and doctorate remain distinct from employment", async ({ page }) => {
  const id = "b478934d-1e4e-5eff-9d5a-3b64b6043046";
  expect(person(id)?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "American School of Prehistoric Research",
    relationship_type: "professional_affiliation", start_date: "1938", end_date: "1939",
  }));
  expect(person(id)?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Harvard University", relationship_type: "student", end_date: "1940",
  }));
  await page.goto(`./people/${id}/`);
  await expect(page.locator('section[aria-labelledby="earlier-affiliations"]')).toContainText("archaeological research fellow");
});

test("Gavoor's earlier federal employer stays qualified, not immediate or last civilian", async ({ page }) => {
  const id = "b4985266-934c-514d-8cf4-6b793bc73c99";
  const profile = person(id);
  expect(profile?.immediate_pre_oss_affiliations).toEqual([]);
  expect(profile?.last_civilian_pre_service).toEqual([]);
  expect(profile?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Office for Emergency Management", relationship_type: "employment",
    start_date: "1941", employer_name_status: "named", claim_confidence: "medium",
    publication_status: "publish_qualified",
  }));
  await page.goto(`./people/${id}/`);
  await expect(page.locator('section[aria-labelledby="earlier-affiliations"]')).toContainText("Office for Emergency Management");
});
