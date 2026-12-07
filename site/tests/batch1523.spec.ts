import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());
function filing(name: string) {
  const hits = people.filter(p => p.display_name === name && p.source_records.some(r => r.box === "787"));
  expect(hits).toHaveLength(1);
  return hits[0];
}

test("NBC employment is attributed to Truhlar, not the separate Truhler filing", async ({ page }) => {
  const truhlar = filing("Jerry Truhlar");
  const truhler = filing("Jerry Truhler");
  expect(truhlar.person_id).not.toBe(truhler.person_id);
  expect(truhlar.last_civilian_pre_service).toEqual([expect.objectContaining({
    canonical_organization: "National Broadcasting Company", relationship_type: "employment",
    end_date: null, temporal_basis: "strongly_date_bounded",
  })]);
  expect(truhlar.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(truhler.last_civilian_pre_service).toHaveLength(0);
  expect(truhler.identity_status).toBe("unresolved");
  await page.goto(`./people/${truhlar.person_id}/`);
  await expect(page.locator('a[href*="1944-BC-YB.pdf#page=64"]').first()).toBeVisible();
});

test("Trutza’s earlier college and Army training do not create a civilian employer", async ({ page }) => {
  const p = filing("John F Trutza");
  expect(p.identity_status).toBe("confirmed");
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "United States Army", role_title: "Infantry basic training",
  })]);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Antioch College", relationship_type: "student",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="/331573/full#page=69"]').first()).toBeVisible();
});

test("Tryforos’s earlier officer training is not confused with an immediate posting or a civilian job", () => {
  const p = filing("Nicholas Tryforos");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Field Artillery Officer Candidate School", relationship_type: "student",
    end_date: "1942-08-25",
  }));
});

test("Tsurutani’s recollected factory work stays unnamed and separate from Manzanar Legal Aid", async ({ page }) => {
  const p = filing("Henry J Tsurutani");
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    role_title: "Factory worker; employer unnamed", temporal_basis: "probable_immediate",
    employer_name_status: "unnamed",
  })]);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Manzanar Relocation Center Legal Aid Section", relationship_type: "government_assignment",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="/ddr-manz-1-89-9/"]').first()).toBeVisible();
});

test("Svend’s Allied role and the Tryons’ independently documented affiliations retain different timing", () => {
  expect(filing("Svend Truelsen").immediate_pre_oss_affiliations).toHaveLength(0);
  expect(filing("Svend Truelsen").last_civilian_pre_service).toContainEqual(expect.objectContaining({
    canonical_organization: "Danish Agricultural Council", end_date: null,
  }));
  expect(filing("Frieda B Tryon").other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "professional_affiliation", temporal_basis: "temporal_relation_uncertain",
  }));
  expect(filing("Robert C Tryon").last_civilian_pre_service).toContainEqual(expect.objectContaining({
    canonical_organization: "University of California, Berkeley", end_date: null,
  }));
});
