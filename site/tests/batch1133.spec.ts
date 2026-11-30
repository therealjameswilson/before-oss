import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let fixture: PersonProfile[] | undefined;
function profiles() {
  return fixture ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
}
function profile(id: string) {
  const person = profiles().find((row) => row.person_id === id);
  if (!person) throw new Error(`Profile missing: ${id}`);
  return person;
}

test("all 46 printed page-223 rows have saved individual outcomes", () => {
  const rows = profiles().flatMap((p) => p.source_records
    .filter((r) => r.pdf_page === 223).map(() => p));
  expect(rows).toHaveLength(46);
  expect(rows.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
});

test("Ikeda's Army assignment, earlier unit, and university studies stay distinct", async ({ page }) => {
  const person = profile("43975eea-6bd0-5bb6-9843-d0e25af9f74c");
  expect(person.immediate_pre_oss_affiliations).toMatchObject([
    { canonical_organization: "United States Army", relationship_type: "military_assignment" },
  ]);
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "University of Hawaii", relationship_type: "student" }),
    expect.objectContaining({ canonical_organization: "442nd Regimental Combat Team", relationship_type: "military_assignment" }),
  ]));
  expect(person.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("link", { name: "Military Intelligence Service (MIS) Registry Merged (alphabetical)" }).first())
    .toHaveAttribute("href", "https://java-us.org/wp-content/uploads/2023/09/7.pdf");
});

test("Icardi appears as a law student, not as a civilian employee", async ({ page }) => {
  const person = profile("a27145c9-546e-59b0-97dc-1dae2a2a7321");
  expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect(person.other_pre_oss_affiliations).toMatchObject([
    { canonical_organization: "University of Pittsburgh", relationship_type: "student", claim_confidence: "high" },
  ]);
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("link", { name: "Memorandum on the Holohan Case" })).toBeVisible();
});

test("Theatre claims stay withheld for a protected mismatch and codes name no employer", () => {
  const hyun = profile("bb68ed1d-2950-5915-be3b-3ac755468265");
  expect(hyun.research_status).toBe("conflicting_sources");
  expect(hyun.other_pre_oss_affiliations).toHaveLength(0);
  const hyde = profile("82de73a0-a94d-5511-ad93-47d6ddda4f97");
  expect(hyde.other_pre_oss_affiliations).toMatchObject([
    { occupation: "Actor", organization_id: null, relationship_type: "unknown" },
  ]);
  const hyder = profile("cce6f057-2c37-5dad-b09b-4c5ddf8f63b4");
  expect(hyder.other_pre_oss_affiliations).toMatchObject([
    { occupation: "Stenographer or typist", organization_id: null, claim_confidence: "medium", temporal_basis: "temporal_relation_uncertain" },
  ]);
});
