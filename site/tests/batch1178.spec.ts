import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const profiles = () => snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const cohort = () => profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 268));
function profile(name: string) {
  const p = profiles().find((candidate) => candidate.display_name === name);
  if (!p) throw new Error(`Missing indexed entry: ${name}`);
  return p;
}

test("page 268 retains all 46 reviewed rows and keeps near-name candidates separate", () => {
  expect(cohort()).toHaveLength(46);
  expect(cohort().flatMap(p => p.source_records.filter(r => r.pdf_page === 268))).toHaveLength(46);
  expect(cohort().every(p => p.research_attempt_count > 0 &&
    !["not_started", "in_progress", "candidate_found"].includes(p.research_status))).toBe(true);
  for (const [first, other] of [
    ["Richard A Lawrence", "Richard L Lawrence"],
    ["Robert G Lawson", "Robert W Lawson"],
    ["William C Lawson", "William E Lawson"],
    ["Edmund J Lavoie", "Edmund J Laudie"],
  ]) {
    const a = profile(first);
    const b = profile(other);
    expect(a.person_id).not.toBe(b.person_id);
    expect(a.possible_duplicate_group).toBeTruthy();
    expect(a.possible_duplicate_group).toBe(b.possible_duplicate_group);
    expect(a.claims).toHaveLength(0);
    expect(b.claims).toHaveLength(0);
  }
  expect(profile("Fay H Lawler").claims).toHaveLength(0);
  expect(profile("Annie S Lawson").claims).toHaveLength(0);
  expect(profile("Victor Lavinskas").claims[0].claim_confidence).toBe("medium");
});

test("Laughlin's last civilian employer and immediate military posting remain separate", async ({ page }) => {
  const p = profile("Clarence J Laughlin");
  expect(p.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ relationship_type: "military_assignment",
      canonical_organization: "Signal Corps Photographic Center (U.S. Army)" }),
  ]);
  expect(p.last_civilian_pre_service).toEqual([
    expect.objectContaining({ canonical_organization: "National Archives of the United States",
      role_title: "Assistant photographer", claim_confidence: "confirmed" }),
  ]);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Vogue", relationship_type: "professional_affiliation",
  }));
  const laverge = profile("Jan Laverge");
  expect(laverge.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(laverge.last_civilian_pre_service).toHaveLength(0);
  expect(laverge.other_pre_oss_affiliations.map(a => a.canonical_organization).sort())
    .toEqual(["American Tobacco Company", "Universal Leaf Tobacco Company"]);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("link", { name: "National Archives of the United States", exact: true }).first()).toBeVisible();
});

test("formatted number-like values printed in rank cells are withheld", async ({ page }) => {
  const p = profile("Gilbert CSP Laursen");
  expect(p.source_records[0].rank_as_indexed).toBe("Number-like value printed in rank column (masked)");
  expect(p.source_records[0].serial_masked).toBeNull();
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByText("Number-like value printed in rank column (masked)", { exact: true }).first()).toBeVisible();
});
