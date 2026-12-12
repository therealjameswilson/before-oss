import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());
const box = people.filter(p => p.source_records.some(r => r.box === "831"));

function filing(name: string): PersonProfile {
  const found = box.filter(p => p.display_name === name);
  expect(found).toHaveLength(1);
  return found[0];
}

test("The documented newspaper role survives without an invented departure or transfer", async ({ page }) => {
  const p = filing("John T Whitaker");
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    organization_name_as_found: "Chicago Daily News Foreign Service",
    relationship_type: "employment",
    end_date: null,
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.getByRole("heading", { level: 1, name: "John T Whitaker" })).toBeVisible();
  await expect(page.getByText("Name in source: Chicago Daily News Foreign Service")).toBeVisible();
});

test("The Whitaker variant and unlinked namesakes stay separate", () => {
  expect(box).toHaveLength(22);
  const p = filing("Charles W Whitaker");
  const variant = people.filter(p => p.display_name === "Charles W Whittaker"
    && p.source_records.some(r => r.box === "834"));
  expect(variant).toHaveLength(1);
  expect(variant[0].person_id).not.toBe(p.person_id);
  expect(p.identity_status).toBe("conflicting");
  for (const name of ["Charles W Whitaker", "Dorothy White", "David White"]) {
    expect(filing(name).other_pre_oss_affiliations).toHaveLength(0);
  }
});

test("The reserve card and author affiliation are not proof of employment", () => {
  for (const [name,kind] of [["Nelson B Whitaker","student"],["Bennett S White Jr.","professional_affiliation"]]) {
    const p = filing(name);
    expect(p.last_civilian_pre_service).toHaveLength(0);
    expect(p.other_pre_oss_affiliations).toEqual([expect.objectContaining({
      relationship_type: kind, end_date: null,
    })]);
  }
});
