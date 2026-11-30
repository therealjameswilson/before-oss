import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let snapshot: PersonProfile[] | undefined;
function profiles() {
  return snapshot ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
}
function find(id: string) {
  const profile = profiles().find((p) => p.person_id === id);
  if (!profile) throw new Error(`Missing profile: ${id}`);
  return profile;
}

test("all printed page 239 rows remain separately represented", () => {
  const group = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 239));
  expect(group).toHaveLength(46);
  expect(group.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 239))).toHaveLength(46);
  expect(group.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
  const kalxon = find("d7843b7f-7599-5d7f-99e2-f734a638fccd");
  expect(kalxon.source_records[0]).toMatchObject({ indexed_last_name: "Kalxon", indexed_first_name: "*", box: "409" });
  for (const [id, last] of [
    ["fe2d6714-e48a-5595-9711-3f83c363d10c", "Kalich"],
    ["8322d59a-4df9-5aee-ac75-dd5b526b2116", "Kalick"],
  ]) {
    const held = find(id);
    expect(held.source_records[0].indexed_last_name).toBe(last);
    expect(held.research_status).toBe("needs_identity_review");
    expect(held.other_pre_oss_affiliations).toHaveLength(0);
  }
});

test("Kalassay's dated payroll does not become an inferred OSS transfer", async ({ page }) => {
  const kalassay = find("dab03523-f9f0-5c1f-948f-8c211e624991");
  expect(kalassay.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(kalassay.last_civilian_pre_service).toHaveLength(0);
  expect(kalassay.other_pre_oss_affiliations).toMatchObject([{
    canonical_organization: "Office of Government Reports",
    relationship_type: "employment",
    role_title: "Assistant clerk, Press Intelligence Division",
    claim_confidence: "high",
  }]);
  await page.goto(`./people/${kalassay.person_id}/`);
  await expect(page.getByRole("link", { name: "Office of Government Reports", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: /Employees on pay roll/ }).first()).toBeVisible();
});

test("Kalnay's editorial employment and qualified radio work stay distinct", async ({ page }) => {
  const kalnay = find("4a6610b8-7010-5a2b-9d48-9e895bebcde3");
  expect(kalnay.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(kalnay.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ organization_name_as_found: "Foreign Language Information Service", relationship_type: "employment", claim_confidence: "high" }),
    expect.objectContaining({ organization_name_as_found: "WWRL", relationship_type: "employment", publication_status: "publish_qualified" }),
    expect.objectContaining({ role_title: "Editor of The New American", relationship_type: "professional_affiliation" }),
  ]));
  await page.goto(`./people/${kalnay.person_id}/`);
  await expect(page.getByRole("link", { name: /Foreign Language Information Service/ }).first()).toBeVisible();
});

test("civilian Army codes and the wartime Greek Desk contact are not employer claims", () => {
  const kai = find("33a8a728-a6b7-5bc0-ac5f-43afe93681df");
  expect(kai.other_pre_oss_affiliations).toMatchObject([{
    relationship_type: "unknown", occupation: "Motor-vehicle mechanic or repairer", organization_id: null,
  }]);
  const kaloudes = find("3c43a2ea-7f83-5c38-94f8-bfc35f98a3f5");
  expect(kaloudes.other_pre_oss_affiliations).toHaveLength(0);
  expect(kaloudes.claims.some((claim) => claim.claim_type === "identity" && claim.claim_text.includes("his boat"))).toBe(true);
  const kaliff = find("55dc83d7-dd22-54bb-8e4c-5f1951491799");
  expect(kaliff.other_pre_oss_affiliations).toMatchObject([{ relationship_type: "military_assignment", publication_status: "publish_qualified" }]);
  expect(kaliff.immediate_pre_oss_affiliations).toHaveLength(0);
});
