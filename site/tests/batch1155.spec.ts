import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let data: PersonProfile[] | undefined;
function profiles() {
  return data ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
}
function profile(name: string, sourcePage = 245) {
  const result = profiles().find((p) => p.display_name === name &&
    p.source_records.some((r) => r.pdf_page === sourcePage));
  if (!result) throw new Error(`Missing profile: ${name}, page ${sourcePage}`);
  return result;
}

test("page 245 has a first review for each of the 46 source rows", () => {
  const group = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 245));
  expect(group).toHaveLength(46);
  expect(group.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 245))).toHaveLength(46);
  expect(group.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
  expect(group.filter((p) => p.research_status === "needs_identity_review")).toHaveLength(36);
  expect(group.filter((p) => p.research_status === "requires_archival_review")).toHaveLength(8);
  expect(group.filter((p) => p.research_status === "conflicting_sources")).toHaveLength(1);
});

test("namesakes and conflicting records stay separate without transferred claims", () => {
  const john = profile("John F Kelly");
  const otherJohn = profile("John F Kelley", 244);
  expect(john.person_id).not.toBe(otherJohn.person_id);
  expect(john.research_status).toBe("conflicting_sources");
  expect(john.claims).toHaveLength(0);
  const thomas = profiles().filter((p) => p.display_name === "Thomas Kelly" &&
    p.source_records.some((r) => r.pdf_page === 245));
  expect(thomas).toHaveLength(2);
  expect(new Set(thomas.map((p) => p.person_id)).size).toBe(2);
  expect(thomas.every((p) => p.claims.length === 0)).toBe(true);
  expect(profile("Rita J Kelley").person_id).not.toBe(profile("Rita Kelly").person_id);
  expect(profile("William B Kelly").claims).toHaveLength(0);
});

test("the corrected Reserve-card notes replace the prior readings without adding attempts", async ({ page }) => {
  const kelley = profile("Joseph C Kelley");
  const kellogg = profile("John F Kellogg");
  for (const person of [kelley, kellogg]) {
    expect(person.research_status).toBe("needs_identity_review");
    expect(person.research_attempt_count).toBe(1);
    expect(person.identity_evidence).toContain("Enlisted Reserve Corps");
    expect(person.identity_evidence).not.toMatch(/registrant a child|birth-year anomaly/);
    expect(person.claims).toHaveLength(0);
  }
  const film = profile("Thomas E Kemenyffy", 246);
  expect(film.last_civilian_pre_service).toHaveLength(0);
  expect(film.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "Focusfilm Kft.", relationship_type: "professional_affiliation" }),
  ]);
  await page.goto(`./people/${kellogg.person_id}/`);
  await expect(page.getByText(/exact-field return is an Enlisted Reserve Corps card/)).toBeVisible();
});

test("Kellis has cited student and Army affiliations, neither classified as employment", async ({ page }) => {
  const kellis = profile("James G Kellis");
  expect(kellis.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(kellis.last_civilian_pre_service).toHaveLength(0);
  expect(kellis.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({canonical_organization:"St. Athanasse International College",relationship_type:"student"}),
    expect.objectContaining({canonical_organization:"U.S. Army Air Corps",relationship_type:"military_assignment"}),
  ]));
  await page.goto(`./people/${kellis.person_id}/`);
  await expect(page.getByRole("heading", { name: "James G Kellis", exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: "St. Athanasse International College", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: /OSS Training in the National Parks/ }).first())
    .toHaveAttribute("href", /ossreborn\.com.*#page=365/);
});
