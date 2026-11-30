import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let page244: PersonProfile[] | undefined;
function profiles() {
  return page244 ??= (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
    .filter((p) => p.source_records.some((r) => r.pdf_page === 244));
}
function profile(name: string) {
  const person = profiles().find((p) => p.display_name === name);
  if (!person) throw new Error(`Missing page 244 profile: ${name}`);
  return person;
}

test("page 244 has a saved review for each of its 46 original rows", () => {
  expect(profiles()).toHaveLength(46);
  expect(profiles().flatMap((p) => p.source_records.filter((r) => r.pdf_page === 244))).toHaveLength(46);
  expect(profiles().every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
  expect(profiles().filter((p) => p.research_status === "needs_identity_review")).toHaveLength(28);
  expect(profile("Lorraine Keiter").source_records[0].box).toBe("420");
  expect(profile("Rex E Keller").claims).toHaveLength(0);
  expect(profile("Frank Kelley").claims).toHaveLength(0);
  expect(profile("Robery T Kehoe").research_status).toBe("needs_identity_review");
});

test("Keene’s graduation and military service are not civilian employment", async ({ page }) => {
  const keene = profile("Katherine Keene");
  expect(keene.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(keene.last_civilian_pre_service).toHaveLength(0);
  expect(keene.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "University of Washington", relationship_type: "student" }),
    expect.objectContaining({ canonical_organization: "Women's Army Auxiliary Corps", relationship_type: "military_assignment" }),
  ]));
  await page.goto(`./people/${keene.person_id}/`);
  await expect(page.getByRole("heading", { name: "Katherine Keene", exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "University of Washington", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: /Women’s Army Corps uniform/ }).first())
    .toHaveAttribute("href", /schlesinger75radcliffe\.org/);
});

test("Keep’s documented job and an Army civilian category stay separate", async ({ page }) => {
  const keep = profile("Champness T Keep");
  expect(keep.last_civilian_pre_service).toEqual([
    expect.objectContaining({ canonical_organization: "Previews, Inc.", relationship_type: "employment" }),
  ]);
  const kehl = profile("Heinz R Kehl");
  expect(kehl.last_civilian_pre_service).toHaveLength(0);
  expect(kehl.claims).toEqual(expect.arrayContaining([
    expect.objectContaining({ claim_confidence: "medium", claim_text: expect.stringContaining("meat") }),
  ]));
  await page.goto(`./people/${keep.person_id}/`);
  await expect(page.getByRole("link", { name: "Previews, Inc.", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: /OSS examination board interviews/ }).first())
    .toHaveAttribute("href", /331585\/full#page=99/);
});
