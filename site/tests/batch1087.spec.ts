import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshots: PersonProfile[] | undefined;
const profiles = () => snapshots ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => profiles().find((p) => p.person_id === id);

test("All 46 page 177 entries have their own saved research disposition", () => {
  const cohort = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 177));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 177))).toHaveLength(46);
  expect(cohort.every((p) => !["not_started", "in_progress"].includes(p.research_status))).toBe(true);
});

test("Virginia Grace's earlier jobs, archaeology and government work do not imply a direct transfer", async ({ page }) => {
  const id = "53deb535-5eda-545c-88fc-de4988750960";
  const p = person(id);
  expect(p?.immediate_pre_oss_affiliations).toEqual([]);
  expect(p?.last_civilian_pre_service).toEqual([]);
  expect(p?.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "The Metropolitan Museum of Art", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "The Brearley School", relationship_type: "employment" }),
    expect.objectContaining({ relationship_type: "professional_affiliation", role_title: "Agora Fellow and records staff member" }),
    expect.objectContaining({ canonical_organization: "United States Department of State", relationship_type: "government_assignment" }),
    expect.objectContaining({ claim_confidence: "medium", role_title: "temporary assignment to unnamed War Department contractor" }),
  ]));
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("Metropolitan Museum of Art");
  await expect(page.locator('main a[href*="Grace_Virginia.pdf#page=2"]').first()).toBeVisible();
});

test("French, banking and wartime sequence leads are not published as employment", () => {
  for (const id of [
    "b822cae1-35bb-5296-aa53-92948980bed5", "72f13e0c-bfd3-56f4-8313-53b962efcc2f",
    "11c221f6-8d8e-50d0-b5ae-d56321f28db0", "bbd407e1-20cd-5736-b349-badb932a21df",
  ]) {
    expect(person(id)?.other_pre_oss_affiliations).toEqual([]);
  }
});

test("A normalized Army concordance keeps the original filing and a qualified category", async ({ page }) => {
  const id = "35f5f2bf-7366-52ec-81e6-d09e77b24fdc";
  const p = person(id);
  expect(p?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "secondary-school teacher or principal", claim_confidence: "medium",
    temporal_basis: "temporal_relation_uncertain",
  }));
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("Alexandre Goulet");
});
