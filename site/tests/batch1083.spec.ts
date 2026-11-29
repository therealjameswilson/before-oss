import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshots: PersonProfile[] | undefined;
const profiles = () => snapshots ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => profiles().find((p) => p.person_id === id);

test("All 46 printed entries on page 173 remain visible with an outcome", () => {
  const cohort = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 173));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 173))).toHaveLength(46);
  expect(cohort.every((p) => !["not_started", "in_progress"].includes(p.research_status))).toBe(true);
});

test("Goldman's federal predecessor and Columbia studies are distinct", async ({ page }) => {
  const id = "424d63ba-e03f-5b2b-b80b-36dbff288bab";
  const p = person(id);
  expect(p?.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "government_assignment", temporal_basis: "explicit_immediate",
  }));
  expect(p?.last_civilian_pre_service).toEqual([]);
  expect(p?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "student", organization_name_as_found: "Columbia University",
  }));
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("research analyst");
  await expect(page.locator("main")).toContainText("Smithsonian");
});

test("Goldsborough's earlier magazine work is documented without asserting an immediate transfer", async ({ page }) => {
  const id = "c4151f0f-66df-576e-b7bb-b992551e5859";
  expect(person(id)?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "employment", organization_name_as_found: "Time magazine", claim_confidence: "high",
  }));
  expect(person(id)?.immediate_pre_oss_affiliations).toEqual([]);
  expect(person(id)?.last_civilian_pre_service).toEqual([]);
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("Fortune");
});

test("Moe's occupation is qualified and Isadore's damaged Army lead is withheld", () => {
  const moe = person("dbcac694-d808-5a4c-816a-712ed5bdaa2a");
  const isadore = person("db5f68dc-7e97-5ff9-b1c9-a5b535a83f2e");
  expect(moe?.immediate_pre_oss_affiliations).toEqual([]);
  expect(moe?.last_civilian_pre_service).toEqual([]);
  expect(moe?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "unknown", claim_confidence: "medium", temporal_basis: "temporal_relation_uncertain",
  }));
  expect(isadore?.other_pre_oss_affiliations).toEqual([]);
});
