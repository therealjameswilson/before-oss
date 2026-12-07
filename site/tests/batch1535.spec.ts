import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());

function filings(name: string, box: number) {
  return people.filter(p => p.display_name === name && p.source_records.some(r => r.box === String(box)));
}

function filing(name: string, box: number) {
  const hits = filings(name, box);
  expect(hits).toHaveLength(1);
  return hits[0];
}

function roles(profile: PersonProfile) {
  return [
    ...profile.immediate_pre_oss_affiliations,
    ...profile.last_civilian_pre_service,
    ...profile.other_pre_oss_affiliations,
  ];
}

test("Box 794: Underhill's continuing housing employment is not a direct OSS transfer", () => {
  const p = filing("Irvin W Underhill", 794);
  expect(roles(p)).toContainEqual(expect.objectContaining({
    organization_name_as_found: "Philadelphia Housing Authority's Richard Allen Homes",
    relationship_type: "employment", end_date: "1951-05", immediate_pre_oss: false,
  }));
});

test("Box 795: Ussachevsky's two California teaching roles are civilian, not Army language study", () => {
  const p = filing("Vladimir Ussachevsky", 795);
  expect(p.last_civilian_pre_service).toEqual(expect.arrayContaining([
    expect.objectContaining({ organization_name_as_found: "Pasadena Junior College", relationship_type: "employment" }),
    expect.objectContaining({ organization_name_as_found: "Roosevelt High", relationship_type: "employment" }),
  ]));
});

test("Box 796: Vaivada's Naujienos city editorship stays an earlier role", () => {
  const p = filing("Anthony S Vaivada", 796);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    organization_name_as_found: "Naujienos", role_title: "city editor",
  }));
  expect(p.immediate_pre_oss_affiliations.some(a => a.organization_name_as_found === "Naujienos")).toBe(false);
});

test("Box 797: Van Beuren's treasurership is not merged into the Cue magazine role", () => {
  const p = filing("Archbold Van Beuren", 797);
  const bylaws = roles(p).find(a => a.role_title === "Corporate treasurer");
  const promoter = roles(p).find(a => a.role_title === "promoter and business associate");
  expect(bylaws?.end_date).toBe("1942-09-25");
  expect(bylaws?.organization_id).toBeTruthy();
  expect(promoter?.organization_id).toBeTruthy();
  expect(bylaws?.organization_id).not.toBe(promoter?.organization_id);
});

test("Box 798: Vanda's CBS work and Army commission are separate and cited", async ({ page }) => {
  const p = filing("Charles Vanda", 798);
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toContainEqual(expect.objectContaining({ canonical_organization: "Columbia Broadcasting System" }));
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    organization_name_as_found: "Special Services Branch", relationship_type: "military_assignment",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="1942-07-27-BC.pdf#page=55"]').first()).toBeVisible();
});

test("Box 799: Van Hart's signed link corroborates Army entry but not an employer", async ({ page }) => {
  const p = filing("John T Van Hart", 799);
  expect(p.identity_status).toBe("confirmed");
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "military_assignment", start_date: "1942-05-18",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="104-10165-10140.pdf#page=12"]').first()).toBeVisible();
});

test("Box 799: same-name and variant filings remain separate", () => {
  const same = filings("John R Vandervoort", 799);
  expect(same).toHaveLength(2);
  expect(new Set(same.map(p => p.person_id)).size).toBe(2);
  expect(same.filter(p => p.claims.some(c => c.claim_type === "occupation" && c.claim_text.includes("students")))).toHaveLength(1);
  expect(filing("Delbert E Van Camplear", 798).person_id).not.toBe(filing("Delbert E Vangampleare", 799).person_id);
});

test("Box 799: Van Driel's namesakes and the oil-association lead do not become employers", async ({ page }) => {
  const jan = filing("Jan W Van Driel", 799);
  const elizabeth = filing("Elizabeth Van Kuyk", 799);
  expect(jan.identity_status).toBe("ambiguous");
  expect(jan.last_civilian_pre_service).toHaveLength(0);
  expect(elizabeth.last_civilian_pre_service).toHaveLength(0);
  await page.goto("./oil-companies/");
  await expect(page.locator(`a[href*="/people/${elizabeth.person_id}/"]`)).toHaveCount(0);
});
