import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let data: PersonProfile[] | undefined;
const people = () => data ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => {
  const p = people().find((profile) => profile.person_id === id);
  if (!p) throw new Error(`Missing profile ${id}`);
  return p;
};
const earlier = (p: PersonProfile) => {
  expect(p.last_civilian_pre_service).toEqual([]);
  expect(p.immediate_pre_oss_affiliations).toEqual([]);
  return p.other_pre_oss_affiliations;
};

test("all 46 source lines on page 207 retain distinct profiles with first reviews", () => {
  const cohort = people().filter((p) => p.source_records.some((r) => r.pdf_page === 207));
  expect(cohort).toHaveLength(46);
  expect(cohort.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 207))).toHaveLength(46);
  expect(cohort.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("Hoshide's newspaper roles and original index columns stay distinct", async ({ page }) => {
  const p = person("562ce43a-5894-5fce-816c-857a19ab5677");
  expect(p.name_variants).toContain("Hideo Hoshide");
  expect(p.source_records).toEqual(expect.arrayContaining([
    expect.objectContaining({ indexed_last_name: "Hideo", indexed_first_name: "Hoshicle" }),
  ]));
  expect(earlier(p)).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "The Japanese American Courier", relationship_type: "employment" }),
    expect.objectContaining({ canonical_organization: "The Minidoka Irrigator", relationship_type: "professional_affiliation" }),
  ]));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("link", { name: "The Japanese American Courier, September 28, 1940" }).first()).toBeVisible();
});

test("Hilger's verified civilian employer, Army service and Higginbottom's studies are separate", async ({ page }) => {
  const hilger = person("1a170a7f-c6c4-5e88-956e-41dc4590d7b8");
  expect(earlier(hilger)).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "State of Illinois", relationship_type: "employment", claim_confidence: "confirmed" }),
    expect.objectContaining({ canonical_organization: "United States Army", relationship_type: "military_assignment" }),
  ]));
  const david = person("b7a6d1e8-3e48-5b1e-8474-fcf24c9aa839");
  expect(earlier(david)).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Princeton University", relationship_type: "student" }),
  ]));
  expect(earlier(david).some((a) => a.relationship_type === "employment")).toBe(false);
  await page.goto(`./people/${hilger.person_id}/`);
  await expect(page.getByRole("link", { name: "Office of Strategic Services board proceedings in Italy" }).first()).toBeVisible();
});

test("different surnames, held codes and an archive-roll pointer do not produce jobs", async ({ page }) => {
  const gene = person("a53e4845-a459-5397-8b40-3d1dd9003643");
  for (const id of [gene.person_id, "f59ba7bb-7745-5c44-a256-d0c8a27867fc", "9b03db59-43f7-51b7-8f17-8f2650609c96",
    "ad180a11-eb67-5da5-ac01-2ab983fc70b2", "7a8aef51-1749-55cb-ad82-8028c621e46b"]) {
    expect(earlier(person(id))).toEqual([]);
  }
  const francis = person("4070e958-f878-56e6-a73b-a6f4cdb9ff43");
  expect(earlier(francis)).toEqual(expect.arrayContaining([
    expect.objectContaining({ publication_status: "publish_qualified", identity_confidence: "probable" }),
  ]));
  await page.goto(`./people/${gene.person_id}/`);
  await expect(page.locator("main")).toContainText("Roll 7");
});
