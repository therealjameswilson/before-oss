import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let cached: PersonProfile[] | undefined;
const all = () => cached ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => all().find((p) => p.person_id === id);

test("Page 183 preserves 46 reviewed people without merging printed rows", () => {
  const cohort = all().filter((p) => p.source_records.some((r) => r.pdf_page === 183));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 183))).toHaveLength(46);
  expect(cohort.every((p) => !["not_started", "in_progress"].includes(p.research_status))).toBe(true);
});

test("Grove's prior schools are student affiliations, not a later doctorate or employer", async ({ page }) => {
  const id = "d996b658-203f-5b2d-8de7-38bc41600b88";
  const profile = person(id);
  expect(profile?.last_civilian_pre_service).toEqual([]);
  expect(profile?.immediate_pre_oss_affiliations).toEqual([]);
  expect(profile?.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Harvard University", relationship_type: "student", role_title: "undergraduate student" }),
    expect.objectContaining({ canonical_organization: "Boston Latin School", relationship_type: "student" }),
  ]));
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("Boston Latin School");
  await expect(page.locator("main")).toContainText("Harvard University");
});

test("Grones's training and Grobin's possible author credit remain qualified", () => {
  const grones = person("ea5b1d93-ee2b-5322-a7f7-3632a2471b1d");
  expect(grones?.last_civilian_pre_service).toEqual([]);
  expect(grones?.immediate_pre_oss_affiliations).toEqual([]);
  expect(grones?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({ relationship_type: "military_assignment", claim_confidence: "medium" }));
  const grobin = person("281bb444-19ee-5849-a28d-bd09b8f01d1d");
  expect(grobin?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "co-author of This Democratic Roosevelt", relationship_type: "unknown", claim_confidence: "medium",
  }));
});

test("Namesakes, conflicting matches and late records do not create earlier jobs", () => {
  for (const id of ["854e9ac3-a349-559b-bb64-94a4e19e7910", "c117033b-3b7d-5097-ae5c-19fd5d3b1488",
    "3cf1c2cb-cb79-5078-9164-6b578d68aabb", "0e75b6c4-b8fe-5998-9922-c342f87b3003"]) {
    expect(person(id)?.other_pre_oss_affiliations).toEqual([]);
  }
  expect(person("a04954e3-2f70-5e13-9d00-a857c9bd5f85")?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "mining or mining-machine operation", relationship_type: "unknown",
  }));
});
