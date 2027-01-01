import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "../tests/people-fixture";

const box = (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(p => p.source_records.some(r => r.box === "847"));

function filing(name: string): PersonProfile {
  const matches = box.filter(p => p.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Wiseman's vessel is a qualified affiliation, and the owner is not his employer", async ({ page }) => {
  expect(box).toHaveLength(20);
  const p = filing("Compton Wiseman");
  expect(p.identity_status).toBe("probable");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "SS Admiral Y. S. Williams", relationship_type: "professional_affiliation", publication_status: "publish_qualified" }),
  ]));
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "SS Admiral Y. S. Williams", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: /Passenger List of the M.S. Gripsholm/ }).first()).toBeVisible();
});

test("Wisner's naval censorship and Withrow's dated legal work are separate pathways", async ({ page }) => {
  const wisner = filing("Frank G Wisner");
  expect(wisner.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ relationship_type: "military_assignment", canonical_organization: "Naval Cable and Radio Censorship Office, New York District" }),
  ]);
  expect(wisner.last_civilian_pre_service).toEqual([
    expect.objectContaining({ canonical_organization: "Carter, Ledyard & Milburn", start_date: "1934", end_date: "1941" }),
  ]);
  const withrow = filing("James R Withrow Jr.");
  expect(withrow.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(withrow.last_civilian_pre_service).toEqual([
    expect.objectContaining({ canonical_organization: "Donovan, Leisure, Newton & Lumbard", end_date: null }),
  ]);
  expect((await page.goto(`./people/${withrow.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "Donovan, Leisure, Newton & Lumbard", exact: true }).first()).toBeVisible();
});

test("Withee and Witt have occupations without a fictional payroll", async ({ page }) => {
  for (const name of ["Everett W Withee", "Dee Ray Witt"]) {
    const person = filing(name);
    expect(person.last_civilian_pre_service).toHaveLength(0);
    expect(person.other_pre_oss_affiliations.every(a => a.relationship_type !== "employment")).toBe(true);
  }
  const witt = filing("Dee Ray Witt");
  expect(witt.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Salt Lake City East High School", relationship_type: "student" }),
    expect.objectContaining({ role_title: "Electrical engineering (reported)", organization_id: null }),
    expect.objectContaining({ role_title: "Paid dance-band musician", organization_id: null }),
  ]));
  expect((await page.goto(`./people/${witt.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("link", { name: "Obituary: Dee Ray Witt" }).first()).toBeVisible();
});
