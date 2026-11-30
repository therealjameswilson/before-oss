import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let people: PersonProfile[] | undefined;
function profiles() {
  return people ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
}
function find(id: string) {
  const person = profiles().find((entry) => entry.person_id === id);
  if (!person) throw new Error(`Missing profile: ${id}`);
  return person;
}

test("printed page 229 retains all 46 entries and first reviews", () => {
  const group = profiles().flatMap((person) => person.source_records
    .filter((row) => row.pdf_page === 229).map(() => person));
  expect(group).toHaveLength(46);
  expect(group.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
  for (const id of [
    "2c51ae91-5916-5c65-94a6-ab7751d99b80", // Henry L Jeffery
    "7b6758d8-373c-5295-9be2-bbef06c139c5", // Henry L Jeffry
    "e87edb29-15db-5501-a102-3ad2b72dc202", // Loy L Jeffers
  ]) {
    const row = find(id);
    expect(row.research_status).toBe("needs_identity_review");
    expect(row.other_pre_oss_affiliations).toHaveLength(0);
  }
});

test("Helen Jaszi's WPA work stays separate from her two educational institutions", async ({ page }) => {
  const person = find("3a92d494-c772-5f63-baac-43356729f6cf");
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ relationship_type: "employment", occupation: "Labor economist",
      claim_confidence: "high", organization_id: "86c97558-d99b-52e9-808b-5ed74a87536a" }),
    expect.objectContaining({ relationship_type: "student", role_title: "Undergraduate student" }),
    expect.objectContaining({ relationship_type: "student", role_title: "Graduate student in economics" }),
  ]));
  expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(person.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByText("Labor economist", { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: /Obituaries: Helen H\. Jaszi/ }).first()).toBeVisible();
});

test("Project Eagle aliases keep compulsory service distinct from earlier mining", async ({ page }) => {
  const miner = find("95eae130-9c0c-5e24-90eb-695fe6340574");
  const serviceman = find("e71ec317-3b57-5924-bfb7-b5fc1b2d6aa1");
  expect(miner.name_variants).toContain("Józef Parlich");
  expect(serviceman.name_variants).toContain("Józef Kowalski");
  expect(miner.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ occupation: "Miner", relationship_type: "unknown", organization_id: null }),
    expect.objectContaining({ role_title: "Conscripted serviceman", relationship_type: "military_assignment" }),
  ]));
  expect(serviceman.other_pre_oss_affiliations).toMatchObject([{
    start_date: "1943-06-24", role_title: "Conscripted serviceman", relationship_type: "military_assignment",
  }]);
  for (const person of [miner, serviceman]) {
    expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(person.last_civilian_pre_service).toHaveLength(0);
  }
  await page.goto(`./people/${serviceman.person_id}/`);
  await expect(page.getByRole("link", { name: /Project Eagle: Polish Intelligence Officers/ }).first()).toBeVisible();
});

test("project and group labels lead to archival context, not individual biographies", async ({ page }) => {
  for (const [id, name, label] of [
    ["5be97b11-323b-5008-918f-5c96ef45eba6", /Javaman, Proj/, /index label for an OSS project/],
    ["dfec0fab-cfc9-511a-9ae0-29010e7bfa0b", /Jedburg, Pers/, /collective personnel label/],
  ] as const) {
    const entry = find(id);
    expect(entry.display_name).toMatch(name);
    expect(entry.other_pre_oss_affiliations).toHaveLength(0);
    expect(entry.research_status).toBe("requires_archival_review");
    await page.goto(`./people/${entry.person_id}/`);
    await expect(page.getByText(label).first()).toBeVisible();
  }
});

test("date checks keep two post-OSS Army entries from becoming earlier roles", () => {
  for (const id of ["b9bc9c1e-48aa-56ce-8d38-88f5d06af83e", "449747b7-b1c2-5bac-980e-9bd1bf6d17cb"]) {
    expect(find(id).other_pre_oss_affiliations).toHaveLength(0);
  }
  const earlier = find("199b7602-306a-582e-a96b-bfae6b424e8f");
  expect(earlier.other_pre_oss_affiliations).toMatchObject([
    { start_date: "1941-07-20", temporal_basis: "documented_prewar", organization_id: null },
  ]);
});
