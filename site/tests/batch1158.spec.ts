import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let records: PersonProfile[] | undefined;
function profiles() {
  records ??= (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
    .filter((p) => p.source_records.some((r) => r.pdf_page === 248));
  return records;
}
function person(name: string) {
  const result = profiles().find((p) => p.display_name === name);
  if (!result) throw new Error(`Missing page 248 profile for ${name}`);
  return result;
}

test("all 46 printed entries have outcomes, and the Kiddie candidates stay separate", () => {
  expect(profiles()).toHaveLength(46);
  expect(profiles().flatMap((p) => p.source_records.filter((r) => r.pdf_page === 248))).toHaveLength(46);
  expect(profiles().every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
  expect(person("J B Kiddie").person_id).not.toBe(person("Jack B Kiddie").person_id);
  expect(person("J B Kiddie").claims).toHaveLength(0);
  expect(person("Jack B Kiddie").claims).toHaveLength(0);
  expect(person("Karim K Key").claims).toHaveLength(0);
});

test("Keuper's first OSS transfer and earlier education remain distinct", async ({ page }) => {
  const p = person("Jerome P Keuper");
  expect(p.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({canonical_organization: "United States Army", relationship_type: "military_assignment"}),
  ]);
  expect(p.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({canonical_organization: "Eastern Kentucky State Teachers College", relationship_type: "student"}),
  ]);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByText(/places Army service immediately before transfer to OSS/).first()).toBeVisible();
});

test("Kida, Kibre and Kidd affiliations do not invent employers", async ({ page }) => {
  const kida = person("Isaku Kida");
  expect(kida.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({canonical_organization: "Oberlin College", relationship_type: "student"}),
  ]));
  expect(kida.other_pre_oss_affiliations.some((a) => a.canonical_organization === "Hokubei Shimpo")).toBe(false);
  const kibre = person("Adele J Kibre");
  expect(kibre.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({canonical_organization: "American Academy in Rome", relationship_type: "professional_affiliation"}),
  ]));
  for (const p of [kida, kibre, person("Coburn B Kidd")]) {
    expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(p.last_civilian_pre_service).toHaveLength(0);
  }
  await page.goto(`./people/${kida.person_id}/`);
  await expect(page.getByText(/to study theology at Oberlin College/).first()).toBeVisible();
});
