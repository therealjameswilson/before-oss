import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());
function filing(name: string) {
  const matches = people.filter(p => p.display_name === name && p.source_records.some(r =>
    r.box === "817" && r.pdf_page === 491));
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Box 817: Eugene Warner's COI assignment does not become an immediate transfer", () => {
  const p = filing("Eugene P Warner");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    organization_name_as_found: "COI", relationship_type: "government_assignment", start_date: "1942-01",
  }));
});

test("Box 817: John Warner's bank and flight group are distinct claims", () => {
  const p = filing("John S Warner");
  expect(p.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    organization_name_as_found: "Union Trust Company", relationship_type: "employment", end_date: "1943-03",
  }));
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    organization_name_as_found: "390th Bombardment Group (H)", relationship_type: "military_assignment",
    temporal_basis: "strongly_date_bounded", end_date: null,
  }));
});

test("Box 817: Sam Warner's different law schools and wartime role retain separate citations", async ({ page }) => {
  const p = filing("Sam B Warner");
  expect(p.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    organization_name_as_found: "Harvard Law School", relationship_type: "employment", claim_confidence: "high",
  }));
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ organization_name_as_found: "University of Oregon Law School", start_date: "1919" }),
    expect.objectContaining({ organization_name_as_found: "Syracuse Law School" }),
    expect.objectContaining({ organization_name_as_found: "War Production Board", temporal_basis: "temporal_relation_uncertain" }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('main a[href*="94497124-59ec-4168-b129-ec55e23a84c2"]').first()).toBeVisible();
});

test("Box 817: W. Lloyd Warner's Harvard appointments do not establish an OSS transfer", () => {
  const p = filing("W. Lloyd Warner");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ organization_name_as_found: "Harvard University", relationship_type: "employment" }),
    expect.objectContaining({ organization_name_as_found: "Harvard School of Business", relationship_type: "employment" }),
    expect.objectContaining({ organization_name_as_found: "University of Chicago", claim_confidence: "high" }),
  ]));
});

test("Box 817: Northam Warren's qualified company role is distinct from Princeton", () => {
  const p = filing("Northam Warren Jr.");
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ organization_name_as_found: "Princeton University", relationship_type: "student" }),
    expect.objectContaining({ organization_name_as_found: "Northam Warren Corporation", relationship_type: "employment", claim_confidence: "medium" }),
  ]));
});

test("Box 817: the filing with a missing given name remains public but unresolved", async ({ page }) => {
  const p = filing("* Warren");
  expect(p.identity_status).toBe("unresolved");
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main").getByText("no first n", { exact: false }).first()).toBeVisible();
});

test("Oil Companies remains a direct route for documented company employment", async ({ page }) => {
  await page.goto("./oil-companies/");
  const ids = await page.locator('main a[href*="/people/"]').evaluateAll(links =>
    [...new Set(links.map(link => link.getAttribute("href")).filter(href => href && /\/people\/[^/?]+\/$/.test(href)))],
  );
  expect(ids).toHaveLength(19);
});
