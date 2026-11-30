import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
const profiles = () => snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => {
  const out = profiles().find((p) => p.person_id === id);
  if (!out) throw new Error(`Missing profile ${id}`);
  return out;
};

test("all 46 page 209 filings retain their individual first reviews", () => {
  const p = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 209));
  expect(p).toHaveLength(46);
  expect(p.flatMap((x) => x.source_records.filter((r) => r.pdf_page === 209))).toHaveLength(46);
  expect(p.every((x) => x.research_attempt_count > 0 && x.research_status !== "not_started")).toBe(true);
});

test("Hinks has separate civilian and military evidence", async ({ page }) => {
  const hinks = person("a1686f4b-3340-5fe5-9a51-a852a6fd1554");
  expect(hinks.last_civilian_pre_service).toEqual(expect.arrayContaining([
    expect.objectContaining({canonical_organization:"J. Walter Thompson Co.",relationship_type:"employment"}),
  ]));
  expect(hinks.immediate_pre_oss_affiliations).toEqual([]);
  expect(hinks.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({canonical_organization:"United States Navy",relationship_type:"military_assignment",
      publication_status:"publish_qualified"}),
  ]));
  await page.goto(`./people/${hinks.person_id}/`);
  await expect(page.getByRole("link",{name:"Broadcasting, September 7, 1942",exact:true}).first()).toBeVisible();
});

test("Hirakawa's immediate affiliation is military; Grandval's parent company is not his employer", () => {
  const h = person("49c6919a-ebae-530d-9889-e49b6d5db622");
  expect(h.immediate_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({canonical_organization:"Women's Army Auxiliary Corps",relationship_type:"military_assignment"}),
  ]));
  expect(h.last_civilian_pre_service).toEqual([]);
  const g = person("1686d97d-b81d-5629-b738-c3c259c3258d");
  expect(g.immediate_pre_oss_affiliations).toEqual([]);
  expect(g.last_civilian_pre_service).toEqual([]);
  expect(g.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({employer_name_status:"unnamed",relationship_type:"employment",organization_id:null}),
  ]));
});

test("unresolved filings stay separate and wartime units do not take on invented dates", () => {
  for (const id of ["89704470-038a-5d54-8d9a-15fa727c15f1","092a9e55-8619-588d-9e59-7dde910e2f7f",
    "2e3cadf2-69e6-5b13-a2ea-e88df3ee1f7b","6ab23616-b60b-51df-b91e-06311dc01162"]) {
    expect(person(id).other_pre_oss_affiliations).toEqual([]);
  }
  const m = person("dca06f3e-aa8e-5e7b-bb5f-9a952012ab52");
  expect(m.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({canonical_organization:"99th Infantry (U.S. Army)",publication_status:"publish_qualified",
      temporal_basis:"temporal_relation_uncertain"}),
  ]));
  expect(m.immediate_pre_oss_affiliations).toEqual([]);
});
