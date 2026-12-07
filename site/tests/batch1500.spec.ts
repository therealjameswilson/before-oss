import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());

test("Talcott's earlier Agora employment has dated evidence without an asserted last employer", async ({ page }) => {
  const p = people().find(x => x.display_name === "Lucy Talcott")!;
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "Secretary of the Agora Excavations", relationship_type: "employment",
    claim_confidence: "high", end_date: null,
  }));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="ASCSA_AR_59_1939-40.pdf"]').first()).toBeVisible();
});

test("Tamotsu's artist groups are separate from Federal Art Project employment", async ({ page }) => {
  const p = people().find(x => x.display_name === "Chuzo Tamotsu")!;
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "employment", start_date: "1935", end_date: "1937", claim_confidence: "high" }),
    expect.objectContaining({ canonical_organization: "An American Group", relationship_type: "professional_affiliation" }),
  ]));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="chuzo-tamotzu-gift.html"]').first()).toBeVisible();
});

test("the Tanabe name disagreement does not publish an occupation from the Army card", async ({ page }) => {
  const p = people().find(x => x.display_name === "Takeo Tanabe")!;
  expect(p.identity_status).toBe("conflicting");
  expect(p.other_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("h1")).toContainText("Takeo Tanabe");
});

test("Tamminga's reserve date and broad civilian category do not identify an employer", async ({ page }) => {
  const p = people().find(x => x.display_name === "Ernest D Tamminga")!;
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "military_assignment", start_date: "1942-09-08" }),
    expect.objectContaining({ relationship_type: "unknown", role_title: "Technicians, except laboratory", end_date: null }),
  ]));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("Army reserve accession");
});
