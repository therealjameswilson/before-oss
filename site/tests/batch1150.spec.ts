import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let data: PersonProfile[] | undefined;
function profiles() {
  return data ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
}
function profile(id: string) {
  const person = profiles().find((p) => p.person_id === id);
  if (!person) throw new Error(`Missing profile: ${id}`);
  return person;
}

test("page 240 preserves all rows, including two separately researched Kaplan filings", () => {
  const group = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 240));
  expect(group).toHaveLength(46);
  expect(group.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 240))).toHaveLength(46);
  expect(group.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
  const ids = ["83f9b366-2bae-57ae-97ee-234e63ed039f", "e42eb6d2-8842-5371-b45a-3af9a8fed252"];
  for (const id of ids) {
    const baruch = profile(id);
    expect(baruch.source_records[0]).toMatchObject({ indexed_first_name: "Baruch", indexed_last_name: "Kaplan", box: "390" });
    expect(baruch.research_status).toBe("needs_identity_review");
    expect(baruch.other_pre_oss_affiliations).toHaveLength(0);
  }
});

test("Kapherr's paid work stays unestablished, with cited education and volunteer roles", async ({ page }) => {
  const mildred = profile("64bc2341-fbf9-57de-9e1a-37c1b34b105d");
  expect(mildred.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(mildred.last_civilian_pre_service).toHaveLength(0);
  expect(mildred.other_pre_oss_affiliations.map((a) => a.relationship_type).sort()).toEqual(["student", "unknown", "volunteer"]);
  await page.goto(`./people/${mildred.person_id}/`);
  await expect(page.getByRole("link", { name: "Butler University", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: /Assembly Opens Chinese Fund Request/ }).first()).toBeVisible();
});

test("Kanazawa's Amache representation and Army training remain distinct", async ({ page }) => {
  const james = profile("b63c6ffb-5921-5203-9dd8-b04136372272");
  expect(james.other_pre_oss_affiliations.map((a) => a.relationship_type).sort())
    .toEqual(["military_assignment", "professional_affiliation", "unknown"]);
  expect(james.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(james.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${james.person_id}/`);
  await expect(page.getByRole("link", { name: /Granada Relocation Center/ }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: /Food for Thought/ }).first()).toBeVisible();
});

test("the Kantianis date conflict and the unattributed studio leads stay separate", () => {
  const kantianis = profile("643826ac-4331-5a15-90c3-cc2953396d9c");
  expect(kantianis.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Stewart W. Thompson", relationship_type: "employment", claim_confidence: "high" }),
    expect.objectContaining({ canonical_organization: "Steward & Skinner", publication_status: "conflicting" }),
  ]));
  expect(kantianis.last_civilian_pre_service).toHaveLength(0);
  for (const id of ["2a1dfa22-0229-57cb-9a27-20b63304816f", "f73827e4-3042-56ff-a9dd-e35e94e0fe51"]) {
    const candidate = profile(id);
    expect(candidate.research_status).toBe("needs_identity_review");
    expect(candidate.other_pre_oss_affiliations).toHaveLength(0);
  }
});
