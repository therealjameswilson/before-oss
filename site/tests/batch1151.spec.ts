import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

let data: PersonProfile[] | undefined;
function profiles() {
  return data ??= JSON.parse(readPeopleSnapshotText()) as PersonProfile[];
}
function profile(id: string) {
  const person = profiles().find((p) => p.person_id === id);
  if (!person) throw new Error(`Missing profile: ${id}`);
  return person;
}

test("all 46 printed page 241 rows retain a distinct reviewed profile", () => {
  const group = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 241));
  expect(group).toHaveLength(46);
  expect(group.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 241))).toHaveLength(46);
  const discovery = new Set(["not_started", "candidate_found", "in_progress"]);
  expect(group.every((p) => p.research_attempt_count > 0 && !discovery.has(p.research_status))).toBe(true);
  expect(group.filter((p) => p.research_status === "needs_identity_review")).toHaveLength(17);
});

test("Karamessines retains the printed name and separate Army and civilian roles", async ({ page }) => {
  const person = profile("9115e792-ec6f-5b0e-b3a6-9f8102e97b2b");
  expect(person.source_records[0]).toMatchObject({ indexed_first_name: "Thoams", box: "391", pdf_page: 241 });
  expect(person.name_variants).toContain("Thomas H. Karamessines");
  expect(person.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ relationship_type: "military_assignment", canonical_organization: "United States Army" }),
  ]);
  expect(person.last_civilian_pre_service).toEqual([
    expect.objectContaining({ relationship_type: "employment", canonical_organization: "New York County District Attorney's Office" }),
  ]);
  expect(person.other_pre_oss_affiliations.every((a) => a.relationship_type === "student")).toBe(true);
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByText("Karamessines | Thoams | H", { exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: /New York County District Attorney/ }).first()).toBeVisible();
});

test("Karasik and Karkalas have verified civilian employers without a claimed immediate transfer", () => {
  for (const [id, employer] of [
    ["1e8c5a23-1bf8-578a-97ee-46aa8199228d", "U.S. Department of Justice"],
    ["fb0ad02a-47e2-50e8-8aba-9fb428da1720", "West Penn Power Company"],
  ]) {
    const person = profile(id);
    expect(person.last_civilian_pre_service).toEqual([
      expect.objectContaining({ canonical_organization: employer, relationship_type: "employment", claim_confidence: "high" }),
    ]);
    expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
  }
});

test("American Super Market is cited as a qualified earlier job only", async ({ page }) => {
  const person = profile("91a76624-747c-508d-ac0c-b2e07271dedb");
  expect(person.identity_status).toBe("probable");
  expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect(person.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "American Super Market", organization_name_as_found: "American Super Mkt",
      relationship_type: "employment", identity_confidence: "probable", claim_confidence: "medium", publication_status: "publish_qualified" }),
  ]);
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("link", { name: "American Super Market", exact: true }).first()).toBeVisible();
  const source = page.getByRole("link", { name: /Polk's Providence City Directory, 1940/ }).first();
  await expect(source).toBeVisible();
  await expect(source).toHaveAttribute("href", /archive\.org\/details\/polksprovidencep1940unse\/page\/n402/);
});

test("unlinked candidate leads and the short-field rejection yield no public job", async ({ page }) => {
  for (const id of ["f722e55b-9b3d-52b3-830d-6cf59aa54002", "6edd2493-9369-5cc8-ac49-5c28fcb3c214",
    "7cec2886-bd7e-53a2-8744-68c966fc05d3"]) {
    const person = profile(id);
    expect(person.claims).toHaveLength(0);
    expect(person.other_pre_oss_affiliations).toHaveLength(0);
    expect(`${person.identity_evidence} ${person.next_action}`).not.toMatch(/poster|pastorate|Manzanar/);
  }
  const leonard = profile("7cec2886-bd7e-53a2-8744-68c966fc05d3");
  await page.goto(`./people/${leonard.person_id}/`);
  await expect(page.getByText(/does not establish that he did not serve/i).first()).toBeVisible();
});
