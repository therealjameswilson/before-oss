import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());

function filing(name: string) {
  const matches = people.filter(p => p.display_name === name && p.source_records.some(r => r.box === "784"));
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("the 1941 AFSC staff record does not merge Lillian Traugott with Trangott", async ({ page }) => {
  const traugott = filing("Lillian Traugott");
  const trangott = filing("Lillian Trangott");
  expect(traugott.person_id).not.toBe(trangott.person_id);
  expect(traugott.identity_status).toBe("high_confidence");
  expect(traugott.last_civilian_pre_service).toHaveLength(0);
  expect(traugott.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(traugott.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "American Friends Service Committee", relationship_type: "employment",
    temporal_basis: "documented_prewar", start_date: null, end_date: null,
  })]);
  expect(trangott.identity_status).toBe("ambiguous");
  expect(trangott.other_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${traugott.person_id}/`);
  await expect(page.locator("main")).toContainText("Administrative staff");
  await expect(page.locator('a[href*="1941%20Annual%20Report.pdf"]').first()).toBeVisible();
});

test("intake codes and a disputed suffix do not make payroll or employment-date claims", () => {
  const george = filing("George Travis");
  expect(george.identity_status).toBe("probable");
  expect(george.name_variants).not.toContain("George Travis Jr.");
  expect(george.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(filing("George M Trate").other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "unknown", temporal_basis: "temporal_relation_uncertain", end_date: null,
  }));
  expect(filing("Alvin W Traub").other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "student", end_date: null,
  }));
  expect(filing("Owen E Treanor").immediate_pre_oss_affiliations).toHaveLength(0);
});

test("Tregor's sculpture work does not imply a payroll employer or last commission date", () => {
  const p = filing("Nison A Tregor");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "professional_affiliation", end_date: null,
  }));
});
