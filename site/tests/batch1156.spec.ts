import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let data: PersonProfile[] | undefined;
function profile(name: string, sourcePage: number) {
  data ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
  const entry = data.find((p) => p.display_name === name &&
    p.source_records.some((r) => r.pdf_page === sourcePage));
  if (!entry) throw new Error(`Missing profile: ${name} on ${sourcePage}`);
  return entry;
}

test("all four previous Army occupation dates use the 1940s", async ({ page }) => {
  const historical = [
    ["Heinz R Kehl", "1942-10-28"], ["Fred J Keinath Jr.", "1943-03-06"],
    ["George W Keleman", "1944-12-01"], ["Otto C Keller Jr.", "1943-02-13"],
  ];
  for (const [name, day] of historical) {
    const entry = profile(name, 244);
    expect(entry.claims).toEqual(expect.arrayContaining([
      expect.objectContaining({claim_text:expect.stringContaining(day),claim_confidence:"medium"}),
    ]));
    expect(entry.claims.every((c) => !/\b204[0-9]-/.test(c.claim_text))).toBe(true);
  }
  await page.goto(`./people/${profile("Heinz R Kehl", 244).person_id}/`);
  await expect(page.getByText(/Army entry dated 1942-10-28/).first()).toBeVisible();
});

test("corrected Reserve-card notes and the Kemenyffy credit retain their boundaries", async ({ page }) => {
  for (const name of ["Joseph C Kelley", "John F Kellogg"]) {
    const entry = profile(name, 245);
    expect(entry.research_attempt_count).toBe(1);
    expect(entry.identity_evidence).toContain("Enlisted Reserve Corps");
    expect(entry.claims).toHaveLength(0);
  }
  const kemenyffy = profile("Thomas E Kemenyffy", 246);
  expect(kemenyffy.last_civilian_pre_service).toHaveLength(0);
  expect(kemenyffy.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({canonical_organization:"Focusfilm Kft.",relationship_type:"professional_affiliation"}),
  ]);
  await page.goto(`./people/${kemenyffy.person_id}/`);
  await expect(page.getByRole("link", { name: "Focusfilm Kft.", exact: true }).first()).toBeVisible();
});

test("named occupational categories do not become employers, even with exact matches", () => {
  const credited = [
    ["William G Kemp Jr.", "1941-07-14", "high"], ["James C Kemper", "1942-05-15", "high"],
    ["Malcolm G Kennedy", "1942-12-05", "medium"], ["Temple R Kennedy", "1943-02-22", "medium"],
  ];
  for (const [name, date, confidence] of credited) {
    const entry = profile(name, 246);
    expect(entry.claims).toEqual(expect.arrayContaining([
      expect.objectContaining({claim_text:expect.stringContaining(date),claim_confidence:confidence}),
    ]));
    expect(entry.last_civilian_pre_service).toHaveLength(0);
    expect(entry.immediate_pre_oss_affiliations).toHaveLength(0);
  }
  expect(profile("William G Kemp", 246).claims).toHaveLength(0);
  expect(profile("Elton L Kennedy", 246).claims).toHaveLength(0);
});

test("all page 246 entries have a saved review and disputed names remain separate", async ({ page }) => {
  const seed = profile("John B Kenkel", 246);
  const entries = data!.filter((p) => p.source_records.some((r) => r.pdf_page === 246));
  expect(entries).toHaveLength(46);
  expect(entries.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 246))).toHaveLength(46);
  expect(entries.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
  for (const names of [["Betty B Kennedy", "Betty M Kennedy"], ["Marian E Kennedy", "Marion Kennedy"]]) {
    const [left, right] = names.map((name) => profile(name, 246));
    expect(left.person_id).not.toBe(right.person_id);
    expect(left.claims).toHaveLength(0);
    expect(right.claims).toHaveLength(0);
  }
  expect(seed.claims).toHaveLength(0);
  expect(profile("George A Kennedy", 246).claims).toHaveLength(0);
  await page.goto(`./people/${seed.person_id}/`);
  await expect(page.getByText(/Neither establishes the OSS filing as his/)).toBeVisible();
});
