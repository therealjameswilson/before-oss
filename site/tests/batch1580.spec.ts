import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "../tests/people-fixture";

const box = (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.box === "841"));

function filing(name: string): PersonProfile {
  const hits = box.filter(p => p.display_name === name);
  expect(hits).toHaveLength(1);
  return hits[0];
}

test("Box 841 Army intake supports occupations, not employers or job dates", async ({ page }) => {
  expect(box).toHaveLength(22);
  for (const [name, occupation] of [
    ["Walker F Williams", "stenographer or typist"],
    ["William B Williams", "photoengraver"],
    ["Benjamin E Williamson", "skilled mechanic or repairman, not elsewhere classified"],
  ]) {
    const p = filing(name);
    expect(p.research_status).toBe("occupation_only_found");
    expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(p.last_civilian_pre_service).toHaveLength(0);
    expect(p.other_pre_oss_affiliations).toEqual([expect.objectContaining({
      occupation, temporal_basis: "temporal_relation_uncertain", end_date: null,
      canonical_organization: null,
    })]);
    expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
    await expect(page.getByRole("heading", { name, level: 1 })).toBeVisible();
  }
});

test("Jayo's provisional match does not turn student editing or 1945 photo work into an employer", async ({ page }) => {
  const p = filing("Jayo Williamson");
  expect(p.identity_status).toBe("probable");
  expect(p.research_status).toBe("needs_identity_review");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual([expect.objectContaining({
    relationship_type: "student", start_date: null, end_date: null,
  })]);
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("heading", { name: p.display_name, level: 1 })).toBeVisible();
});

test("The Box 841 review preserves David's correction and does not assign Wyman an employer", async () => {
  const david = filing("David Williamson");
  expect(david.research_status).toBe("verified_employer_found");
  expect(david.last_civilian_pre_service).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "United States Department of State", relationship_type: "employment" }),
  ]));
  expect(filing("Wyman Williams").other_pre_oss_affiliations).toHaveLength(0);
});
