import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());
function person(name: string) {
  const matches = people.filter(p => p.display_name === name && p.source_records.some(r => r.box === "780"));
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Tofte's shipping employer, qualified last civilian job, and Army predecessor stay distinct", async ({ page }) => {
  const p = person("Hans V Tofte");
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "East Asiatic Company", relationship_type: "employment", start_date: "1929", end_date: null,
  }));
  expect(p.last_civilian_pre_service).toEqual([expect.objectContaining({
    canonical_organization: "Københavns Frugtauktioner", claim_confidence: "medium", start_date: "1938", end_date: "1941",
  })]);
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "United States Army", relationship_type: "military_assignment", start_date: null,
  })]);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).toContainText("qualified lead");
  await expect(page.locator('a[href*="Kraks_BB_1957/T.htm"]').first()).toBeVisible();
});

test("Toda's dated student record does not date the Maryland job or prove an OSS predecessor", () => {
  const p = person("Honey M Toda");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({
      canonical_organization: "University of Maryland", relationship_type: "student", end_date: "1944-12-22",
    }),
    expect.objectContaining({
      canonical_organization: "University of Maryland", relationship_type: "employment", start_date: null,
      temporal_basis: "temporal_relation_uncertain",
    }),
  ]));
});

test("only the linked Paul Todd filing receives the reserve accession; first Army postings stay distinct", () => {
  const todds = people.filter(p => p.display_name === "Paul H Todd" && p.source_records.some(r => r.box === "780"));
  expect(todds).toHaveLength(2);
  const confirmed = todds.find(p => p.identity_status === "confirmed")!;
  const unresolved = todds.find(p => p.identity_status === "unresolved")!;
  expect(confirmed.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    start_date: "1942-12-09", role_title: "Army reserve accession; activation unknown",
  }));
  expect(unresolved.other_pre_oss_affiliations).toHaveLength(0);
  expect(confirmed.immediate_pre_oss_affiliations).toHaveLength(0);
  const ralph = person("Ralph R Toledano");
  expect(ralph.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(ralph.last_civilian_pre_service).toContainEqual(expect.objectContaining({ canonical_organization: "The New Leader" }));
});

test("the out-of-sequence Tordter row retains its printed box and move annotation", async ({ page }) => {
  const p = person("Dwight M Tordter");
  expect(p.source_records).toContainEqual(expect.objectContaining({
    pdf_page: 470, box: "780", notes_as_indexed: "? Move t",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("? Move t");
});
