import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let data: PersonProfile[] | undefined;
const people = () => data ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
function person(id: string) {
  const p = people().find((candidate) => candidate.person_id === id);
  if (!p) throw new Error(`Missing profile ${id}`);
  return p;
}

test("Page 204 keeps all 46 filings and saves every first review", () => {
  const profiles = people().filter((p) => p.source_records.some((r) => r.pdf_page === 204));
  expect(profiles).toHaveLength(46);
  expect(profiles.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 204))).toHaveLength(46);
  expect(profiles.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("Henquet and Heppner have earlier cited jobs, not inferred immediate employers", async ({ page }) => {
  for (const [id, employer, match] of [
    ["1469f03e-3f92-56c6-843a-1e9fead7e79a", "Schlumberger (U.S. well-logging operations)", /Schlumberger/],
    ["0b1b68e8-fe5b-5add-857a-09689ef1dbaf", "Donovan, Leisure, Newton and Lumbard", /Donovan.*Leisure.*Lumbard/],
  ] as const) {
    const p = person(id);
    expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
      expect.objectContaining({ canonical_organization: employer, relationship_type: "employment", claim_confidence: "high" }),
    ]));
    expect(p.immediate_pre_oss_affiliations).toEqual([]);
    expect(p.last_civilian_pre_service).toEqual([]);
    await page.goto(`./people/${p.person_id}/`);
    await expect(page.locator("main")).toContainText(match);
  }
});

test("Herbst's employment and reporting are distinct; Dorothy's role stays qualified", async ({ page }) => {
  const j = person("461e3f46-e5c6-5f4f-9b23-fe1254cd73be");
  expect(j.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Office of the Coordinator of Information", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "New York Post", relationship_type: "professional_affiliation" }),
  ]));
  expect(j.immediate_pre_oss_affiliations).toEqual([]);
  await page.goto(`./people/${j.person_id}/`);
  await expect(page.getByRole("link", { name: "An Introduction to Josephine Herbst, Novelist" }).first()).toBeVisible();
  const d = person("abc2d276-b2bd-5e82-bb0f-afc4f82600b6");
  expect(d.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "government_assignment", claim_confidence: "medium" }),
  ]));
  expect(d.last_civilian_pre_service).toEqual([]);
});

test("A 1935 observation and a wartime transfer do not invent prior employers", async ({ page }) => {
  const c = person("16a21fe2-91b2-5d26-a12f-5b2783081e27");
  expect(c.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "military_assignment", claim_confidence: "medium" }),
  ]));
  expect(c.immediate_pre_oss_affiliations).toEqual([]);
  await page.goto(`./people/${c.person_id}/`);
  await expect(page.locator("main")).toContainText(/infantry team/i);
  const l = person("57b6b1a3-d5f7-51e4-bf88-9eef29ba6746");
  expect(l.other_pre_oss_affiliations).toEqual([]);
  expect(l.immediate_pre_oss_affiliations).toEqual([]);
});
