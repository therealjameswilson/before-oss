import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());
const person = (name: string) => people.find(row => row.display_name === name)!;

test("Allison Thomas's qualified accession is separate from the Army predecessor and unnamed legal work", async ({ page }) => {
  const p = person("Allison K Thomas");
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army", temporal_basis: "explicit_immediate", start_date: null,
  }));
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "military_assignment", start_date: "1941-06-03", claim_confidence: "medium" }),
    expect.objectContaining({ role_title: "Lawyer in Lansing", relationship_type: "unknown", end_date: null }),
  ]));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="p=11087046"]').first()).toBeVisible();
});

test("post-dissolution Army records do not produce earlier jobs", async ({ page }) => {
  for (const [name,date] of [["Albert Thomas","1945-10-31"], ["Francis L Thomas","1945-11-07"]]) {
    const candidates=people.filter(p=>p.display_name===name && p.source_records.some(r=>r.box==="773"));
    expect(candidates).toHaveLength(1);
    const p=candidates[0];
    expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
    expect(p.research_status).toBe("needs_temporal_review");
    await page.goto(`./people/${p.person_id}/`);
    await expect(page.locator("main")).toContainText(date);
  }
});

test("Lorres Thomas retains documented cadet and commission dates without a presumed 1939 accession", () => {
  const p=person("Lorres C Thomas");
  expect(p.identity_status).toBe("confirmed");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type:"student", start_date:"1940-07-01", end_date:"1943-06-01" }),
    expect.objectContaining({ relationship_type:"military_assignment", start_date:"1943-06-01" }),
  ]));
  expect(p.other_pre_oss_affiliations.some(a=>a.start_date?.startsWith("1939"))).toBe(false);
});

test("Edward G Thomas's March 1945 card is not a verified end date for work", () => {
  const p=people.find(row=>row.display_name==="Edward G Thomas" && row.source_records.some(r=>r.box==="773"))!;
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type:"military_assignment", start_date:"1945-03-16", temporal_basis:"temporal_relation_uncertain" }),
    expect.objectContaining({ role_title:"Carpenters", relationship_type:"unknown", end_date:null }),
  ]));
  expect(p.last_civilian_pre_service).toHaveLength(0);
});
