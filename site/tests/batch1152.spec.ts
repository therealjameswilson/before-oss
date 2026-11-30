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

test("all 46 printed page 242 rows have distinct profiles and a saved review", () => {
  const group = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 242));
  expect(group).toHaveLength(46);
  expect(group.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 242))).toHaveLength(46);
  const discovery = new Set(["not_started", "candidate_found", "in_progress"]);
  expect(group.every((p) => p.research_attempt_count > 0 && !discovery.has(p.research_status))).toBe(true);
  expect(group.filter((p) => p.research_status === "needs_identity_review")).toHaveLength(25);
});

test("Katz and Katzki retain separate last civilian employers and wartime pathways", () => {
  const katz = profile("4a9422e1-b804-5a1f-a2d9-fe0528262925");
  const katzki = profile("69fd289d-fb61-56ac-8f39-9aca421d69e5");
  expect(katz.last_civilian_pre_service).toEqual([
    expect.objectContaining({ canonical_organization: "War Production Board", relationship_type: "employment", claim_confidence: "high" }),
  ]);
  expect(katz.immediate_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "United States Navy", relationship_type: "military_assignment" }),
  ]);
  expect(katzki.last_civilian_pre_service).toEqual([
    expect.objectContaining({ canonical_organization: "American Jewish Joint Distribution Committee", relationship_type: "employment", claim_confidence: "high" }),
  ]);
  expect(katzki.immediate_pre_oss_affiliations).toHaveLength(0);
});

test("Paramount employment is earlier only; Peking University was education", async ({ page }) => {
  const person = profile("baa29a22-bc96-50a3-8a0a-8d12b013b6da");
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(person.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ canonical_organization: "Paramount Pictures", relationship_type: "employment", claim_confidence: "high" }),
    expect.objectContaining({ canonical_organization: "Peking University", relationship_type: "student", claim_confidence: "medium" }),
  ]));
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("link", { name: /Paramount Pictures/ }).first()).toBeVisible();
  const article = page.getByRole("link", { name: /A Manhã/ }).first();
  await expect(article).toBeVisible();
  await expect(article).toHaveAttribute("href", /hemeroteca-pdf\.bn\.gov\.br/);
});

test("Denver Tailor Supply remains a qualified earlier lead", async ({ page }) => {
  const person = profile("b1367b83-39c7-532a-b7ae-a9c408ca5bec");
  expect(person.identity_status).toBe("probable");
  expect(person.last_civilian_pre_service).toHaveLength(0);
  expect(person.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(person.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "Denver Tailor Supply", claim_confidence: "medium",
      publication_status: "publish_qualified" }),
  ]);
  await page.goto(`./people/${person.person_id}/`);
  await expect(page.getByRole("link", { name: "Denver Tailor Supply", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: /80 years of service to drycleaners/ }).first()).toBeVisible();
});

test("wartime reference does not publish a speculative civilian match", async ({ page }) => {
  const kaufman = profile("96857072-b8bf-5b45-a54d-902b09914f66");
  expect(kaufman.other_pre_oss_affiliations).toHaveLength(0);
  expect(kaufman.claims).toHaveLength(1);
  expect(kaufman.claims[0].claim_type).toBe("identity");
  expect(JSON.stringify(kaufman)).not.toMatch(/merchant seaman|ALBA\.058/i);
  expect(profile("15219e20-6625-5397-a2a3-e69ac7c5e839").claims).toHaveLength(0);
  await page.goto(`./people/${kaufman.person_id}/`);
  await expect(page.getByText(/employed by OSS in 1943/i).first()).toBeVisible();
  await expect(page.getByText(/merchant seaman/i)).toHaveCount(0);
});

test("roster-confirmed occupation is not a named employer and adjacent spelling remains distinct", () => {
  const katsaros = profile("84978c25-0504-56c1-80b1-3feacf165673");
  expect(katsaros.identity_status).toBe("confirmed");
  expect(katsaros.name_variants).toContain("George E. Katsaros");
  expect(katsaros.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ occupation: "Waiter, except in a private household", relationship_type: "unknown" }),
  ]);
  const names = ["8e49c1f6-71cb-52a5-8663-0572b6b8518c", "6c4024dd-a053-584c-9eff-2a6c26989f4e"]
    .map((id) => profile(id).source_records[0].indexed_last_name);
  expect(names).toEqual(["Kaufmann", "Kaufmannn"]);
});
