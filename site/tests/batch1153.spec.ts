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

test("all 46 page 243 rows have distinct saved first reviews", () => {
  const group = profiles().filter((p) => p.source_records.some((r) => r.pdf_page === 243));
  expect(group).toHaveLength(46);
  expect(group.flatMap((p) => p.source_records.filter((r) => r.pdf_page === 243))).toHaveLength(46);
  expect(group.every((p) => p.research_attempt_count > 0 && p.research_status !== "not_started")).toBe(true);
  expect(group.filter((p) => p.research_status === "needs_identity_review")).toHaveLength(25);
});

test("oil directory includes the historical Venezuelan employer, not the gas utility or excluded namesake", async ({ page }) => {
  const kearny = profile("879d41ac-b1dd-578c-aea0-ab13cce62e95");
  expect(kearny.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(kearny.last_civilian_pre_service).toEqual([
    expect.objectContaining({ canonical_organization: "Standard Oil Company of Venezuela", relationship_type: "employment" }),
  ]);
  await page.goto("./oil-companies/");
  await expect(page.getByText(/18 people in the current research dataset/)).toBeVisible();
  await expect(page.getByRole("link", { name: /Cresson H Kearny/ })).toBeVisible();
  await expect(page.getByRole("link", { name: "Standard Oil Company of Venezuela", exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: /James S Kaylor|Howard R Keck|Washington Gas Light Company/ })).toHaveCount(0);
});

test("Kazazean’s civilian role and intervening Army posting stay distinct", async ({ page }) => {
  const kazazean = profile("fc415e67-3235-537b-9bdf-8a81fb7a1b27");
  expect(kazazean.last_civilian_pre_service).toEqual([
    expect.objectContaining({ canonical_organization: "United States War Department", claim_confidence: "high" }),
  ]);
  expect(kazazean.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(kazazean.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ relationship_type: "military_assignment", temporal_basis: "probable_immediate" }),
  ]);
  await page.goto(`./people/${kazazean.person_id}/`);
  await expect(page.getByRole("link", { name: /United States War Department/ }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: /OSS personnel examination board minutes/ }).first())
    .toHaveAttribute("href", /331573\/full#page=58/);
});

test("Mercury and Washington Gas Light are inspectable qualified leads", async ({ page }) => {
  const kearns = profile("b0104270-710c-5470-a8e0-2d9779da44e0");
  const kaylor = profile("33776bd6-1b42-5016-8bf1-af1848c7c728");
  expect(kearns.identity_status).toBe("probable");
  expect(kearns.last_civilian_pre_service).toEqual([
    expect.objectContaining({ canonical_organization: "Mercury Engineering Company", publication_status: "publish_qualified" }),
  ]);
  expect(kaylor.identity_status).toBe("probable");
  expect(kaylor.last_civilian_pre_service).toHaveLength(0);
  expect(kaylor.other_pre_oss_affiliations).toEqual([
    expect.objectContaining({ canonical_organization: "Washington Gas Light Company", claim_confidence: "medium" }),
  ]);
  await page.goto(`./people/${kearns.person_id}/`);
  await expect(page.getByRole("link", { name: "Mercury Engineering Company", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: /Robert W. Kearns Papers/ }).first())
    .toHaveAttribute("href", /sova\.si\.edu\/record\/nmah\.ac\.1406/);
});

test("the Stanley Kazinauskas filings remain separate without a duplicated career", () => {
  const filings = profiles().filter((p) =>
    p.display_name === "Stanley Kazinauskas" && p.source_records.some((r) => r.pdf_page === 243),
  );
  expect(filings).toHaveLength(2);
  expect(new Set(filings.map((p) => p.person_id)).size).toBe(2);
  expect(filings.flatMap((p) => p.source_records.map((r) => r.box)).sort()).toEqual(["392", "394"]);
  expect(filings.every((p) => p.claims.length === 0)).toBe(true);
});
