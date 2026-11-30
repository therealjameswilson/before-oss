import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let entries: PersonProfile[] | undefined;
function cohort() {
  entries ??= (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
    .filter((p) => p.source_records.some((r) => r.pdf_page === 249));
  return entries;
}
function profile(name: string) {
  const found = cohort().find((p) => p.display_name === name);
  if (!found) throw new Error(`Missing page 249 profile for ${name}`);
  return found;
}

test("page 249 is covered without treating disputed identities as careers", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap((p) => p.source_records.filter((r) => r.pdf_page === 249))).toHaveLength(46);
  expect(cohort().every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
  for (const name of ["William F Kilgore","Albion L Kilbreth","John L Kimney","Peter Kim","Jacob F Kinder"]) {
    expect(profile(name).claims).toHaveLength(0);
  }
});

test("Kimm's immediate and civilian categories share the evidenced employer", async ({ page }) => {
  const p = profile("Diamond Kimm");
  const job = expect.objectContaining({canonical_organization:"Triplett & Barton",relationship_type:"employment"});
  expect(p.immediate_pre_oss_affiliations).toEqual([job]);
  expect(p.last_civilian_pre_service).toEqual([job]);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({canonical_organization:"Berg Metals Company",relationship_type:"employment"}),
    expect.objectContaining({canonical_organization:"Colorado School of Mines",relationship_type:"student"}),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByText(/chem[i]st at Triplett & Barton/).first()).toBeVisible();
});

test("Kilgour, Kilby and Kiley retain different chronology and evidence categories", async ({ page }) => {
  const kilgour = profile("Frederick G Kilgour");
  expect(kilgour.last_civilian_pre_service).toEqual([
    expect.objectContaining({canonical_organization:"Harvard College Library"}),
  ]);
  expect(kilgour.immediate_pre_oss_affiliations).toHaveLength(0);
  const kilby = profile("Jack S Kilby");
  expect(kilby.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({canonical_organization:"United States Army Signal Corps",relationship_type:"military_assignment"}),
  ]);
  expect(kilby.last_civilian_pre_service).toHaveLength(0);
  const kiley = profile("Daniel U Kiley");
  expect(kiley.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({canonical_organization:"United States Housing Authority",relationship_type:"employment"}),
    expect.objectContaining({canonical_organization:"National Park Service",relationship_type:"employment"}),
  ]));
  expect(kiley.immediate_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${kilgour.person_id}/`);
  await expect(page.getByText(/worked at the Harvard College Library from 1935 to 1942/).first()).toBeVisible();
});
