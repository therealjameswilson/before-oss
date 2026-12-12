import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const box = (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.box === "837"));

function filing(name: string): PersonProfile {
  const matches = box.filter(p => p.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("The supported predecessor is an Army posting and not a civilian employer", async ({ page }) => {
  expect(box).toHaveLength(24);
  const p = filing("Woodrow Wilkins");
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    organization_name_as_found: "Replacement Depot in Italy",
    relationship_type: "military_assignment",
    temporal_basis: "explicit_immediate",
  })]);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ role_title: "Truck driver and chauffeur", end_date: null }),
    expect.objectContaining({ occupation: "farm hand on a general farm", end_date: null }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("heading", { level: 1, name: "Woodrow Wilkins" })).toBeVisible();
  await expect(page.getByRole("link", { name: "OSS Personnel Board report" }).first()).toBeVisible();
});

test("A Justice departure conflict does not cancel the verified job", async ({ page }) => {
  const p = filing("Hubert L Will");
  const identified = expect.objectContaining({
    organization_name_as_found: "U.S. Alien Property Custodian",
    relationship_type: "employment",
    temporal_basis: "strongly_date_bounded",
    end_date: null,
  });
  expect(p.immediate_pre_oss_affiliations).toEqual([identified]);
  expect(p.last_civilian_pre_service).toEqual([identified]);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ organization_name_as_found: "Tax Division, Department of Justice", end_date: null }),
    expect.objectContaining({ canonical_organization: "University of Chicago", relationship_type: "student" }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("heading", { name: "Evidence conflicts" })).toBeVisible();
  await expect(page.getByRole("link", { name: "Inter Vivos Transfers: Trusts and Powers of Appointments" }).first()).toBeVisible();
});

test("The two Myra filings have separate open records and no published jobs", async ({ page }) => {
  const filings = [filing("Myra M Wilkens"), filing("Myra M Wilkins")];
  expect(filings[0].person_id).not.toBe(filings[1].person_id);
  for (const p of filings) {
    expect(p.research_status).toBe("requires_archival_review");
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
    await page.goto(`./people/${p.person_id}/`);
    await expect(page.getByRole("heading", { level: 1, name: p.display_name })).toBeVisible();
  }
});
