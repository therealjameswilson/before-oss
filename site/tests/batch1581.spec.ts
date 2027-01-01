import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "../tests/people-fixture";

const box = (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.box === "842"));

function filing(name: string): PersonProfile {
  const matches = box.filter(p => p.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Williford's earlier railroad work is public; the undated Gulf lead does not enter employer data", async ({ page }) => {
  expect(box).toHaveLength(27);
  const p = filing("Buck M Williford");
  expect(p.research_status).toBe("documented_prewar_employer_found");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Texas and Pacific Railway", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "United States Army Signal Corps", relationship_type: "military_assignment" }),
  ]));
  expect(p.other_pre_oss_affiliations).toHaveLength(2);
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "Radio telegrapher took his talents to war" }).first()).toBeVisible();
  expect((await page.goto("./oil-companies/"))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "Buck M Williford", exact: true })).toHaveCount(0);
});

test("Donald R retains his indexed spelling and shows the identity issue without the candidate's school", async ({ page }) => {
  const p = filing("Donald R Willmott");
  expect(p.identity_status).toBe("conflicting");
  expect(p.research_status).toBe("conflicting_sources");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toHaveLength(0);
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("heading", { name: "Donald R Willmott", exact: true })).toBeVisible();
  await expect(page.getByText(/institutional records identify the OSS translator as Donald Earl/).first()).toBeVisible();
});

test("Leonard's earlier signals service and Allan's university employment remain distinct", async ({ page }) => {
  const p = filing("Leonard R.D. Willmott");
  expect(p.identity_status).toBe("high_confidence");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    canonical_organization: "Royal Corps of Signals", relationship_type: "military_assignment",
  })]);
  const a = filing("Allan A Willman");
  expect(a.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(a.last_civilian_pre_service).toEqual([expect.objectContaining({
    canonical_organization: "University of Wyoming", relationship_type: "employment", end_date: null,
  })]);
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "London Gazette supplement: Military Medal awards" }).first()).toBeVisible();
});
