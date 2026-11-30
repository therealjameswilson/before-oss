import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let people: PersonProfile[] | undefined;
function profiles() {
  return people ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
}
function find(id: string) {
  const entry = profiles().find((person) => person.person_id === id);
  if (!entry) throw new Error(`Missing profile: ${id}`);
  return entry;
}

test("all 46 page 231 entries have follow-up outcomes without merging the two Jett or Jevas rows", () => {
  const group = profiles().flatMap((person) => person.source_records
    .filter((row) => row.pdf_page === 231).map(() => person));
  expect(group).toHaveLength(46);
  expect(group.every((p) => p.research_attempt_count >= 2 &&
    !["not_started", "in_progress", "candidate_found"].includes(p.research_status))).toBe(true);
  for (const name of ["John Jett", "Gust Jevas"]) {
    expect(group.filter((p) => p.display_name === name)).toHaveLength(2);
  }
});

test("Jibilian's Navy training is immediate military affiliation, not a civilian employer", async ({ page }) => {
  const person = find("7fe2c6a4-996b-5747-b447-208b0fb99843");
  expect(person.immediate_pre_oss_affiliations).toMatchObject([{
    role_title: "Navy radioman in training", relationship_type: "military_assignment",
    temporal_basis: "explicit_immediate", claim_confidence: "high",
  }]);
  expect(person.last_civilian_pre_service).toHaveLength(0);
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByText("Navy radioman in training", { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: /Announcing the Passing of Arthur/ }).first()).toBeVisible();
});

test("the three 99th Infantry assignments are earlier military service, without exact transfer dates", () => {
  const subjects = [
    ["bc3c4747-fe52-5831-8d37-fa4d473c4b49", "Company D"],
    ["af14e6f2-69e1-56cc-970c-407725af44cd", "Company D"],
    ["f3353c9f-607f-518f-931f-89326037d38d", "Headquarters Company"],
  ];
  for (const [id, role] of subjects) {
    const person = find(id);
    expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([expect.objectContaining({
      role_title: role, relationship_type: "military_assignment",
      organization_id: "a520c0e7-81d8-5aea-90d7-ddb0b2ce5eff", claim_confidence: "high",
    })]));
    expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(person.last_civilian_pre_service).toHaveLength(0);
  }
});

test("only the corroborated Jevas and Johanson records get occupations; namesakes and field collisions stay held", () => {
  const foundry = find("0b10903c-68c9-5805-a3ff-8adee0b86507");
  expect(foundry.other_pre_oss_affiliations).toMatchObject([{
    occupation: "Foundry work, skilled category, not elsewhere classified", organization_id: null, claim_confidence: "medium",
  }]);
  const stock = find("81a994fb-aef6-52e7-9e2f-0e531cd7f94e");
  expect(stock.other_pre_oss_affiliations).toMatchObject([{ occupation: "Stock clerk", organization_id: null }]);
  for (const id of [
    "e7744921-928b-51a1-addf-789376eb33e8", // unnumbered Gust Jevas
    "79a4f5fd-673a-53cb-a095-bf26b29ac5ba", // Fred J Johansen, not Johanson
    "30f0c192-10e0-5f22-919e-5d6099437fcb", // Starley Jinks, postwar-only Skelly discovery
    "5cd6737a-0d5e-5195-8749-15ef7015428f", // Gloria T Joehren, government role undated
    "2a3edd02-9557-5453-9131-7c7e64d66a92", // Walter Jessel, SSU date unresolved for this filing
  ]) {
    const person = find(id);
    expect(person.other_pre_oss_affiliations).toHaveLength(0);
    expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
    expect(person.last_civilian_pre_service).toHaveLength(0);
  }
  for (const id of ["9dba95e9-613a-5f91-a8b6-a3a5ab537f22", "59f9900f-6b80-568b-af05-1a7eaa84c292",
    "00e82e12-1c42-51af-bd72-74d8e70fafc8"]) {
    expect(find(id).identity_status).toBe("conflicting");
    expect(find(id).other_pre_oss_affiliations).toHaveLength(0);
  }
});
