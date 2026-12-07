import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());
function filing(name: string, box: number) {
  const matches = people.filter(p => p.display_name === name && p.source_records.some(r => r.box === String(box)));
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Box 807: Voigt's studio work remains earlier employment", () => {
  const p = filing("Lou Bernard Voigt", 807);
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Skidmore, Owings & Merrill",
    organization_name_as_found: "Skidmore, Owings and Merrill (SOM)",
    relationship_type: "employment",
  }));
});

test("Box 808: Vonneuman's bank job and Army training remain separate", () => {
  const p = filing("Nicholas A Vonneuman", 808);
  expect(p.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    organization_name_as_found: "National City Bank of New York", relationship_type: "employment",
  }));
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "military_assignment",
  }));
});

test("Box 809: Vujnovich's civilian employment and military pathway are separately cited", async ({ page }) => {
  const p = filing("George M Vujnovich", 809);
  expect(p.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    organization_name_as_found: "Pan American Airways", end_date: "1942-10", claim_confidence: "confirmed",
  }));
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "military_assignment", start_date: "1942-10", end_date: "1943-08",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('main a[href*="digitalcollections.hoover.org"]').first()).toBeVisible();
});

test("Box 810: Wagener's byline is not his last employer", () => {
  const p = filing("Siegfried Wagener", 810);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ organization_name_as_found: "Chicago Times", relationship_type: "professional_affiliation" }),
    expect.objectContaining({ organization_name_as_found: "Chicago Abendpost", relationship_type: "employment", claim_confidence: "medium" }),
  ]));
});

test("Box 811: Harvey's unsupported student assignment is withheld and the conflict is cited", async ({ page }) => {
  const p = filing("Harvey W Wainwright", 811);
  expect(p.identity_status).toBe("conflicting");
  expect(p.other_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  const conflicts = page.getByRole("region", { name: "Evidence conflicts" });
  await expect(conflicts).toBeVisible();
  await expect(conflicts.locator('a[href*="catalog.archives.gov/id/1263923"]').first()).toBeVisible();
});

test("Box 811: earlier journalism, Allied service and education do not become one employment claim", () => {
  const wake = filing("Nancy Wake", 811);
  expect(wake.identity_status).toBe("probable");
  expect(wake.last_civilian_pre_service).toHaveLength(0);
  expect(wake.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(wake.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ organization_name_as_found: "Hearst group of newspapers", relationship_type: "employment" }),
    expect.objectContaining({ relationship_type: "government_assignment" }),
  ]));
  const waith = filing("Eugene Merse Waith", 811);
  expect(waith.last_civilian_pre_service).toContainEqual(expect.objectContaining({ organization_name_as_found: "Yale" }));
  expect(waith.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    organization_name_as_found: "Cambridge University", relationship_type: "student",
  }));
});

test("Oil Companies still links to 19 distinct documented profiles", async ({ page }) => {
  await page.goto("./oil-companies/");
  const ids = await page.locator('main a[href*="/people/"]').evaluateAll(links =>
    [...new Set(links.map(link => link.getAttribute("href")).filter(href => href && /\/people\/[^/?]+\/$/.test(href)))],
  );
  expect(ids).toHaveLength(19);
});
