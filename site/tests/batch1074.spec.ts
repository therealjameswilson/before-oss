import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let people: PersonProfile[] | undefined;
const profiles = () => people ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
const person = (id: string) => profiles().find((p) => p.person_id === id);

test("All 46 page 164 rows have individual review dispositions", () => {
  const pageProfiles = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 164));
  expect(pageProfiles).toHaveLength(46);
  expect(pageProfiles.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 164))).toHaveLength(46);
  expect(pageProfiles.every((p) => !["not_started", "in_progress", "candidate_found"].includes(p.research_status))).toBe(true);
});

test("A postwar Sun Oil job does not enter the oil-company category", async ({ page }) => {
  const id = "3acf1273-fe78-50de-8176-2f512f9204f1";
  expect(person(id)?.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "Saint Anthony High School", relationship_type: "student", end_date: "1945",
  }));
  await page.goto(`./people/${id}/`);
  await expect(page.locator('section[aria-labelledby="earlier-affiliations"]')).toContainText("Saint Anthony High School");
  await page.goto("./oil-companies/");
  await expect(page.getByRole("heading", { name: "People who worked for oil companies", level: 1 })).toBeVisible();
  await expect(page.locator(`a[href$="/people/${id}/"]`)).toHaveCount(0);
});

test("Gavreledes casualty linkage is not copied to the other row", async ({ page }) => {
  const first = person("5ed3f3cf-faff-542d-b87e-bbec2c3b0b40");
  const id = "9bab4a3d-0f63-58a9-968b-104bbbb40e5a";
  expect(first?.identity_status).toBe("ambiguous");
  expect(first?.claims).toEqual([]);
  expect(person(id)?.immediate_pre_oss_affiliations).toEqual([]);
  expect(person(id)?.claims).toContainEqual(expect.objectContaining({
    claim_type: "identity", claim_text: expect.stringContaining("casualty record"),
  }));
  await page.goto(`./people/${id}/`);
  await expect(page.locator('section[aria-labelledby="evidence"]')).toContainText("Army casualty record");
});

test("Gellért's earlier jobs and the disputed start of OSS service remain separate", async ({ page }) => {
  const id = "b0be7ca0-aa78-5d3a-a07e-af36aabf1482";
  const profile = person(id);
  expect(profile?.immediate_pre_oss_affiliations).toEqual([]);
  expect(profile?.last_civilian_pre_service).toEqual([]);
  expect(profile?.other_pre_oss_affiliations.map((a) => a.relationship_type)).toContain("government_assignment");
  expect(profile?.other_pre_oss_affiliations.filter((a) => a.relationship_type === "employment")).toHaveLength(2);
  expect(profile?.claims).toContainEqual(expect.objectContaining({ publication_status: "conflicting" }));
  await page.goto(`./people/${id}/`);
  await expect(page.locator('section[aria-labelledby="earlier-affiliations"]')).toContainText("Pesti Hírlap");
  await expect(page.locator('section[aria-labelledby="evidence-conflicts"]')).toContainText("Sources differ on when Gellért began work for OSS");
});
