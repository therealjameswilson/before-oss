import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people = (): PersonProfile[] => JSON.parse(readPeopleSnapshotText());

test("the Rochester lawyer candidate is not published as an established employer", async ({ page }) => {
  const profiles = people();
  const e = profiles.find(p => p.display_name === "Arthur E Sutherland")!;
  const f = profiles.find(p => p.display_name === "Arthur F Sutherland")!;
  expect(e.identity_status).toBe("ambiguous");
  expect(f.person_id).not.toBe(e.person_id);
  for (const p of [e, f]) {
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
    expect(p.last_civilian_pre_service).toHaveLength(0);
    await page.goto(`./people/${p.person_id}/`);
    await expect(page.locator("h1")).toContainText(p.display_name);
  }
});

test("Swadesh's 1939 assembly is separate from his Mexican teaching work", async ({ page }) => {
  const p = people().find(x => x.display_name === "Morris H Swadesh")!;
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({
      canonical_organization: "Primera Asamblea de Filólogos y Lingüistas de México",
      relationship_type: "professional_affiliation",
    }),
    expect.objectContaining({
      canonical_organization: "Instituto Politécnico Nacional",
      relationship_type: "employment", start_date: null, end_date: null,
    }),
  ]));
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.other_pre_oss_affiliations.some(a => a.canonical_organization === "Escuela Nacional de Antropología e Historia")).toBe(false);
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator('a[href*="20810/22219/43771"]').first()).toBeVisible();
});

test("the confirmed Soffner alias does not merge both Henry Sutton filings", async ({ page }) => {
  const profiles = people();
  const so = profiles.find(p => p.display_name === "Heinrich C Soffner")!;
  const other = profiles.find(p => p.display_name === "Henry C Sutton")!;
  expect(so.identity_status).toBe("confirmed");
  expect(so.source_records).toEqual(expect.arrayContaining([
    expect.objectContaining({ indexed_last_name: "Sutton", pdf_page: 456 }),
    expect.objectContaining({ indexed_last_name: "Soffner", pdf_page: 437 }),
  ]));
  expect(other.identity_status).toBe("ambiguous");
  expect(other.other_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${so.person_id}/`);
  await expect(page.locator("main")).toContainText("Zentralverein kaufmännischer Angestellter");
});

test("John Sutton's duplicate Army cards support October 12, not December 10", async ({ page }) => {
  const p = people().find(x => x.display_name === "John H Sutton")!;
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    canonical_organization: "United States Army", start_date: "1942-10-12",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main")).toContainText("October 12, 1942");
});
