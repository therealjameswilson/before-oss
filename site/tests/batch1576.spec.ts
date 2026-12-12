import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const filings = (JSON.parse(readPeopleSnapshotText()) as PersonProfile[])
  .filter(person => person.source_records.some(r => r.box === "838"));

function find(name: string): PersonProfile {
  const matches = filings.filter(p => p.display_name === name);
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Documented theater associations are not counted as previous employers", async ({ page }) => {
  expect(filings).toHaveLength(25);
  const actor = find("Max Willenz");
  expect(actor.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(actor.last_civilian_pre_service).toHaveLength(0);
  expect(actor.other_pre_oss_affiliations).toEqual(expect.arrayContaining(
    ["Theater an der Wien", "Metropoltheater, Berlin", "Casa Mañana, New York"].map(
      name => expect.objectContaining({
        canonical_organization: name,
        relationship_type: "professional_affiliation",
        end_date: null,
      }),
    ),
  ));
  expect((await page.goto(`./people/${actor.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("heading", { level: 1, name: "Max Willenz" })).toBeVisible();
  await expect(page.getByRole("link", { name: "The Billboard: Casa Mañana, New York" }).first()).toBeVisible();
});

test("Separate Willard and Willette/Willetis filings retain their review status", () => {
  const maybeSame = filings.filter(p => ["Stanley E Willard", "Harriet A Willetis", "Harriet A Willette"].includes(p.display_name));
  expect(maybeSame).toHaveLength(4);
  expect(new Set(maybeSame.map(p => p.person_id)).size).toBe(4);
  expect(new Set(maybeSame.map(p => p.possible_duplicate_group)).size).toBe(2);
  for (const p of maybeSame) {
    expect(p.identity_status).toBe("ambiguous");
    expect(p.research_status).toBe("requires_archival_review");
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
  }
});

test("A shared protected field does not assign the other filing's occupation", async ({ page }) => {
  const p = find("Jack A William");
  expect(p.research_status).toBe("conflicting_sources");
  expect(p.other_pre_oss_affiliations).toHaveLength(0);
  expect((await page.goto(`./people/${p.person_id}/`))?.status()).toBe(200);
  await expect(page.getByRole("heading", { name: "Evidence conflicts" })).toBeVisible();
  await expect(page.getByText("Jack A. William and William A. Jack are separately indexed.", {
    exact: false,
  }).first()).toBeVisible();
});
