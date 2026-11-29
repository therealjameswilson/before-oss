import { expect, test } from "@playwright/test";
import { readPeopleSnapshotText } from "./people-fixture";

type Profile = {
  person_id: string;
  research_status: string;
  source_records: { pdf_page: number }[];
  immediate_pre_oss_affiliations: Record<string, unknown>[];
  last_civilian_pre_service: Record<string, unknown>[];
  other_pre_oss_affiliations: Record<string, unknown>[];
};

let pageRoster: Profile[] | undefined;
const roster = (): Profile[] =>
  pageRoster ??= (JSON.parse(readPeopleSnapshotText()) as Profile[]).filter((person) =>
    person.source_records.some((row) => row.pdf_page === 158));

test("Page 158 has 46 separately preserved and reviewed profiles", () => {
  const people = roster();
  expect(people).toHaveLength(46);
  expect(new Set(people.map(({ person_id }) => person_id)).size).toBe(46);
  for (const { research_status } of people) {
    expect(["not_started", "in_progress", "candidate_found"]).not.toContain(research_status);
  }
});

test("Fujii's immediate federal employment stays separate from his editorship", async ({ page }) => {
  const id = "8b57f491-9880-51e0-9b78-32c6cb753e51";
  const profile = roster().find((person) => person.person_id === id);
  expect(profile?.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "Office of War Information", relationship_type: "employment" }),
  ]);
  expect(profile?.last_civilian_pre_service).toEqual([]);
  expect(profile?.other_pre_oss_affiliations).toContainEqual(
    expect.objectContaining({ canonical_organization: "Dōhō", relationship_type: "professional_affiliation" }));
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("Office of War Information");
});

test("Fultz's Tirana school and Red Cross affiliation are separate", async ({ page }) => {
  const id = "fd405e10-35bf-52c1-b01c-c56ce47d8ea9";
  const profile = roster().find(({ person_id }) => person_id === id);
  expect(profile?.immediate_pre_oss_affiliations).toEqual([]);
  expect(profile?.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Albanian Vocational School", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "American Red Cross", relationship_type: "professional_affiliation" }),
  ]));
  await page.goto(`./people/${id}/`);
  await expect(page.locator("main")).toContainText("Albanian Vocational School");
});

test("Fuqua's coded occupation does not leak candidate oil employers", async ({ page }) => {
  const id = "7021ab52-73d2-5c3c-afe9-9e94cc0ecacc";
  const profile = roster().find(({ person_id }) => person_id === id);
  expect(profile?.other_pre_oss_affiliations).toContainEqual(
    expect.objectContaining({ role_title: "petroleum-refining occupation", relationship_type: "unknown" }));
  expect(JSON.stringify(profile)).not.toMatch(/Sun Oil|Howard County Refining/);
  await page.goto("./oil-companies/");
  await expect(page.locator(`main a[href*="${id}"]`)).toHaveCount(0);
});

test("Funari and Furnari remain separate without the shared Army occupation", () => {
  for (const id of ["2cc588b4-66d3-5c91-ba3c-bb7126debff0", "5ab128bc-790b-587f-8618-79825daeccc4"]) {
    const person = roster().find(({ person_id }) => person_id === id);
    expect(person?.research_status).toBe("needs_identity_review");
    expect(person?.other_pre_oss_affiliations).toEqual([]);
  }
});
