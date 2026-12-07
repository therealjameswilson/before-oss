import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());
const person = (name: string) => people.find(row => row.display_name === name)!;

test("Alphonse Thiele's recruitment site is distinct from Army entry and the unnamed machinist job", async ({ page }) => {
  const p = person("Alphonse P Thiele");
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    city: "Camp Mackall", temporal_basis: "explicit_immediate", start_date: null,
  }));
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "military_assignment", start_date: "1940-10" }),
    expect.objectContaining({ occupation: "machinist", relationship_type: "unknown", end_date: null }),
  ]));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="/331573/full#page=40"]').first()).toBeVisible();
});

test("Annie Thinesse's probable liaison identification does not imply a newspaper employer", async ({ page }) => {
  const p = person("Annie Thinesse");
  expect(p.identity_status).toBe("probable");
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "French Resistance", relationship_type: "professional_affiliation",
    temporal_basis: "temporal_relation_uncertain", claim_confidence: "medium",
  }));
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="SHDGR_16P_T.pdf"]').first()).toBeVisible();
});

test("Riggs is reported earlier employment for a probable junior candidate", async ({ page }) => {
  const p = person("Corcoran Thom");
  expect(p.identity_status).toBe("probable");
  expect(p.research_status).toBe("needs_identity_review");
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Riggs National Bank", claim_confidence: "medium", start_date: "1928", end_date: null,
  }));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="Banking_1944-04"]').first()).toBeVisible();
});

test("Anthony and Anton C Thomann have distinct dated military accessions and occupation categories", () => {
  const a=person("Anthony Thomann"), b=person("Anton C Thomann");
  expect(a.person_id).not.toBe(b.person_id);
  for (const [p,date,role] of [
    [a,"1942-07-17","Bookkeepers and cashiers, except bank cashiers"],
    [b,"1941-12-19","Motor-vehicle mechanics and repairmen"],
  ] as const) {
    expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
      expect.objectContaining({ relationship_type: "military_assignment", start_date: date }),
      expect.objectContaining({ relationship_type: "unknown", role_title: role, end_date: null }),
    ]));
  }
});
