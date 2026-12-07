import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const profiles = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());

test("Stonborough's education, unnamed firm, self-employment and immediate OPA role are not conflated", async ({ page }) => {
  const p = profiles().find(p => p.display_name === "Thomas Stonborough")!;
  expect(p.immediate_pre_oss_affiliations).toEqual([expect.objectContaining({
    relationship_type: "government_assignment", temporal_basis: "explicit_immediate",
  })]);
  expect(p.last_civilian_pre_service).toEqual([expect.objectContaining({ relationship_type: "self_employment" })]);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "University of Vienna", relationship_type: "student" }),
    expect.objectContaining({ role_title: "Worked for an unnamed exchange firm", claim_confidence: "medium" }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  const report = page.getByRole("link", { name: "Report of OSS Board of Officers examination at Bastia, Corsica", exact: true }).first();
  await expect(report).toBeVisible();
  await expect(report).toHaveAttribute("href", "https://digitalcollections.hoover.org/internal/media/dispatcher/331570/full#page=7");
});

test("Reserve cards, the Stokes conflict and the postwar Stogdill lead supply no immediate assignment", () => {
  const people=profiles();
  for (const name of ["James W Stokes", "Norman E Stoller", "James K Stokes", "Lloyd K Stogdill"]) {
    const p=people.find(p => p.display_name === name)!;
    expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(p.last_civilian_pre_service).toHaveLength(0);
    expect(p.other_pre_oss_affiliations.some(a => a.relationship_type === "military_assignment")).toBe(false);
  }
});
