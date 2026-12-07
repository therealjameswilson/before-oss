import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());
function person(name: string) {
  const matches = people.filter(row =>
    row.display_name === name && row.source_records.some(source => source.box === "774"),
  );
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Benjamin Thompson's education and work remain qualified and his OSS chronology conflict is cited", async ({ page }) => {
  const p = person("Benjamin C Thompson");
  expect(p.identity_status).toBe("probable");
  expect(p.research_status).toBe("conflicting_sources");
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Navy", relationship_type: "military_assignment",
    temporal_basis: "probable_immediate", claim_confidence: "medium", start_date: null,
  }));
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Yale University", relationship_type: "student", end_date: "1941" }),
    expect.objectContaining({ canonical_organization: "University of Virginia", relationship_type: "student" }),
    expect.objectContaining({ canonical_organization: "United States Army Corps of Engineers", relationship_type: "professional_affiliation" }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  const conflict = page.getByRole("region", { name: "Evidence conflicts" });
  await expect(conflict).toContainText("spring 1945");
  await expect(conflict.locator('a[href*="arccadigest.org"]').first()).toBeVisible();
});

test("Paul Thomle's confirmed identity does not make his Army posting or transfer date certain", async ({ page }) => {
  const p = person("Paul P Thomle");
  expect(p.identity_status).toBe("confirmed");
  expect(p.research_status).toBe("needs_temporal_review");
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army", relationship_type: "military_assignment",
    claim_confidence: "medium", temporal_basis: "probable_immediate", start_date: null, end_date: null,
  }));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="casematepublishers.com"]').first()).toBeVisible();
});

test("Frances K and Frances M Thompson stay separate and do not inherit an Army card's occupation", async ({ page }) => {
  const k = person("Frances K Thompson");
  const m = person("Frances M Thompson");
  expect(k.person_id).not.toBe(m.person_id);
  expect(k.identity_status).toBe("conflicting");
  for (const p of [k, m]) {
    expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(p.last_civilian_pre_service).toHaveLength(0);
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
    await page.goto(`./people/${p.person_id}/`);
    await expect(page.getByRole("heading", { name: p.display_name, exact: true })).toBeVisible();
  }
  await page.goto(`./people/${k.person_id}/`);
  await expect(page.getByRole("region", { name: "Evidence conflicts" })).toContainText("Frank K Thompson");
});

test("Granville Thompson's reserve accession does not date the end of accounting work", () => {
  const p = person("Granville K Thompson");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "military_assignment", start_date: "1942-10-03" }),
    expect.objectContaining({ role_title: "Accountants and auditors", relationship_type: "unknown", end_date: null }),
  ]));
  expect(p.last_civilian_pre_service).toHaveLength(0);
});
