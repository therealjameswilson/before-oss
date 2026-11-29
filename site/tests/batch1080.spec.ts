import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshots: PersonProfile[] | undefined;
const profiles = () => snapshots ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => profiles().find((p) => p.person_id === id);

test("All 46 page 170 rows remain distinct and have a saved outcome", () => {
  const cohort = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 170));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 170))).toHaveLength(46);
  expect(cohort.every((p) => !["not_started", "in_progress"].includes(p.research_status))).toBe(true);
});

test("Ginke's Navy assignment, last civilian yard and earlier yard are separate", async ({ page }) => {
  const id = "4cb48dea-aee3-57a6-be09-11cb2db594ee";
  const p = person(id);
  expect(p?.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "military_assignment", organization_name_as_found: "United States Navy",
  }));
  expect(p?.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    relationship_type: "employment", organization_name_as_found: "Burger Boat",
  }));
  expect(p?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "employment", organization_name_as_found: "Dunphy",
  }));
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("Burger Boat");
  await expect(page.locator("main")).toContainText("Dunphy");
  await expect(page.locator("main")).toContainText("United States Navy");
});

test("Givan's corroborated Army entry does not resolve his second same-name filing", async ({ page }) => {
  const corroborated = "246f17f8-64a1-5700-bd19-8df0e55dfd38";
  const separate = "b656a909-1db9-5916-ad54-8e01e1a7af10";
  expect(person(corroborated)?.research_status).toBe("requires_archival_review");
  expect(person(separate)?.research_status).toBe("needs_identity_review");
  for (const id of [corroborated, separate, "0355de70-e55f-5023-b15d-4c6b1051e9f2"]) {
    expect(person(id)?.immediate_pre_oss_affiliations).toEqual([]);
    expect(person(id)?.last_civilian_pre_service).toEqual([]);
  }
  await page.goto(`./people/${separate}/`);
  await expect(page.locator("main")).toContainText("Walker F Givan");
  await expect(page.locator("main")).not.toContainText("dated 12 January 1943 agrees");
});

test("Glander's studio remains a qualified lead with the original Box 270 locator", async ({ page }) => {
  const id = "46c9bce8-b185-54d3-85de-9313f4c44aab";
  expect(person(id)?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "employment", publication_status: "publish_qualified", organization_name_as_found: "Glander Art Studio",
  }));
  expect(person(id)?.last_civilian_pre_service).toEqual([]);
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("270");
  await expect(page.locator("main")).toContainText("identity remains provisional");
});
