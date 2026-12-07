import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());

function filing(name: string, box: number) {
  const hits = people.filter(p => p.display_name === name && p.source_records.some(r => r.box === String(box)));
  expect(hits).toHaveLength(1);
  return hits[0];
}

test("Box 788: Tuckerman's COI assignment does not name her dress-shop employer", () => {
  const p = filing("Laura W Tuckerman", 788);
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Office of the Coordinator of Information", temporal_basis: "probable_immediate",
  }));
  expect(p.last_civilian_pre_service).toHaveLength(0);
});

test("Box 789: Tumbiolo's CIO role is not a verified payroll employer", () => {
  const p = filing("Barney R Tumbiolo", 789);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Congress of Industrial Organizations", role_title: "Union organizer",
  }));
  expect(p.last_civilian_pre_service).toHaveLength(0);
});

test("Box 790: Twamley's earlier WOC work is distinct from his last civilian employer", () => {
  const p = filing("Edgar H Twamley", 790);
  expect(p.last_civilian_pre_service).toContainEqual(expect.objectContaining({ canonical_organization: "WBEN Inc." }));
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "WOC (Davenport radio station)", role_title: "Announcer",
  }));
});

test("Box 791: Tweedy's postwar oil work stays out of his pre-OSS record", async ({ page }) => {
  const p = filing("John B Tweedy", 791);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations.map(a => a.relationship_type).sort()).toEqual(["military_assignment", "student"]);
  await page.goto("./oil-companies/");
  await expect(page.locator(`a[href*="/people/${p.person_id}/"]`)).toHaveCount(0);
});

test("Box 792: Tyson's brokerage employment and partnership are separate", () => {
  const p = filing("John Tyson", 792);
  expect(p.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    canonical_organization: "Hutchinson, Rivinus & Co.", role_title: "partner", start_date: "1936",
  }));
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Hutchinson, Rivinus & Co.", role_title: "Insurance brokerage employee before partnership", start_date: "1927",
  }));
});

test("Box 793: Uberti's source separates civilian practice from Army medical service", async ({ page }) => {
  const p = filing("Bruno Uberti", 793);
  expect(p.identity_status).toBe("confirmed");
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army Medical Corps", relationship_type: "military_assignment",
    start_date: "1941-03", end_date: null,
  }));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: null, role_title: "Practicing physician",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="/331573/full#page=9"]').first()).toBeVisible();
});

test("Box 793: Udvari's 1939 Army enlistment is not civilian work", async ({ page }) => {
  const p = filing("Louis D Udvari", 793);
  expect(p.identity_status).toBe("confirmed");
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army", start_date: "1939-08", relationship_type: "military_assignment",
  }));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="/331532/full#page=12"]').first()).toBeVisible();
});

test("Box 793: Ulich's three appointments stay distinct and Ullman's unsourced employer stays withheld", () => {
  const ulich = filing("Robert Ulich", 793);
  const ullman = filing("Robert Ullman", 793);
  expect(ulich.person_id).not.toBe(ullman.person_id);
  expect(ulich.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    canonical_organization: "Harvard Graduate School of Education", temporal_basis: "probable_immediate",
  }));
  expect(ulich.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Technische Hochschule Dresden", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "Saxon Ministry of Education", relationship_type: "government_assignment" }),
  ]));
  expect(ullman.last_civilian_pre_service).toHaveLength(0);
  expect(ullman.other_pre_oss_affiliations).toHaveLength(0);
});
