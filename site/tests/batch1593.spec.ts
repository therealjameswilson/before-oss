import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "../tests/people-fixture";

const people = JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
function find(name: string): PersonProfile {
  const matches = people.filter(p => p.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Wright's earlier mission employment remains distinct from later Columbia teaching and Columbia is student status", async ({ page }) => {
  const person = find("Edwin M Wright");
  expect(person.identity_status).toBe("high_confidence");
  expect(person.archival_file.nara_catalog_id).toBeNull();
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect(person.immediate_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization:"Columbia University", relationship_type:"student", claim_confidence:"medium" }),
  ]));
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({
      canonical_organization:"Board of Foreign Missions of the Presbyterian Church in the U.S.A.",
      relationship_type:"employment", claim_confidence:"high",
    }),
  ]));
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("link", { name:/A Panacea for the Ills of the Country/ }).first()).toBeVisible();
});

test("Mundy Wright retains a file locator without publishing the conflicted Army occupation", async ({ page }) => {
  const person = find("Mundy P Wright");
  expect(person.identity_status).toBe("conflicting");
  expect(person.research_status).toBe("conflicting_sources");
  expect(person.archival_file).toEqual(expect.objectContaining({ nara_catalog_id:"203233636", reviewed:false }));
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("link", { name:"NAID 203233636" }))
    .toHaveAttribute("href","https://catalog.archives.gov/id/203233636");
  await expect(page.getByText("transportation occupation, not elsewhere classified", { exact:true })).toHaveCount(0);
});

test("both Robert G. Wright filings retain separate direct profile routes", async ({ page }) => {
  const repeated = people.filter(p => p.display_name === "Robert G Wright");
  expect(repeated).toHaveLength(2);
  expect(new Set(repeated.map(p => p.person_id)).size).toBe(2);
  expect(new Set(repeated.map(p => p.identity_status))).toEqual(new Set(["conflicting","ambiguous"]));
  for (const person of repeated) {
    const response = await page.goto(`./people/${person.person_id}/`);
    expect(response?.status()).toBe(200);
    await expect(page.getByRole("heading", { name:"Robert G Wright", exact:true })).toBeVisible();
  }
});
