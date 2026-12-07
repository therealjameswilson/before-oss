import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());
function filing(name: string, box: number) {
  const matches = people.filter(p => p.display_name === name && p.source_records.some(r => r.box === String(box)));
  expect(matches).toHaveLength(1);
  return matches[0];
}

test("Box 800: Van Nice retains the documented private employer", () => {
  const p = filing("Robert L Van Nice", 800);
  expect([...p.last_civilian_pre_service, ...p.other_pre_oss_affiliations]).toContainEqual(
    expect.objectContaining({ organization_name_as_found: expect.stringContaining("William Emerson"), relationship_type: "employment" }),
  );
});

test("Box 801: Vasiliou's Weather Bureau employment is distinct from the OSS assignment", () => {
  const p = filing("Helen Vasiliou", 801);
  expect([...p.last_civilian_pre_service, ...p.other_pre_oss_affiliations]).toContainEqual(
    expect.objectContaining({ organization_name_as_found: expect.stringContaining("Weather Bureau"), relationship_type: "employment" }),
  );
});

test("Box 802: duplicate Vella names do not share a stable profile ID", () => {
  const matches = people.filter(p => p.display_name === "Anthony J Vella" && p.source_records.some(r => r.box === "802"));
  expect(matches).toHaveLength(2);
  expect(new Set(matches.map(p => p.person_id)).size).toBe(2);
});

test("Box 803: Verrill's earlier law firm and Veselinovich's conflict remain visible", () => {
  const p = filing("Robinson Verrill", 803);
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    organization_name_as_found: "Verrill, Hale, Booth & Ives",
    relationship_type: "employment",
  }));
  expect(filing("Joseph Veselinovich", 803).research_status).toBe("conflicting_sources");
});

test("Box 804: the Vetlesen filings and the two Viertel careers stay separate", () => {
  const fred = filing("Frederick Vetlesen", 804);
  const george = filing("George Vetlesen", 804);
  expect(fred.identity_status).toBe("confirmed");
  expect(george.research_status).toBe("needs_identity_review");
  expect(fred.person_id).not.toBe(george.person_id);
  const p = filing("Peter Viertel", 804);
  const b = filing("Berthold Viertel", 804);
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({ relationship_type: "military_assignment" }));
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    organization_name_as_found: "Warner Bros.", relationship_type: "employment",
  }));
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: expect.stringContaining("Saboteur"), relationship_type: "professional_affiliation",
  }));
  expect(b.identity_status).toBe("probable");
  expect(b.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    organization_name_as_found: "Fox Film Corporation", claim_confidence: "medium",
  }));
});

test("Box 805: Vietor's conflicting agency dates have direct citations, not an employer claim", async ({ page }) => {
  const p = filing("Thomas F Vietor Jr.", 805);
  expect(p.research_status).toBe("conflicting_sources");
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.claims.filter(c => c.claim_confidence === "conflicting" && c.claim_text.includes("Ruthrauff"))).toHaveLength(2);
  await page.goto(`./people/${p.person_id}/`);
  const conflicts = page.getByRole("region", { name: "Evidence conflicts" });
  await expect(conflicts).toBeVisible();
  await expect(conflicts.locator('a[href*="paw.princeton.edu"]').first()).toBeVisible();
  await expect(conflicts.locator('a[href*="device.report"]').first()).toBeVisible();
});

test("Box 805: Vilm and Vigneras keep separate appointments, military service and education", () => {
  const v = filing("Elizabeth E Vilm", 805);
  expect(v.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    organization_name_as_found: "Crater Lake National Park Service", start_date: "1941-06", end_date: "1943-02",
  }));
  expect(v.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    organization_name_as_found: "Rogue River National Forest", relationship_type: "employment", end_date: "1941-06-14",
  }));
  const m = filing("Marcel Vigneras", 805);
  expect(m.last_civilian_pre_service).toHaveLength(0);
  expect(m.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    organization_name_as_found: "French Army", relationship_type: "military_assignment",
  }));
  expect(m.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    organization_name_as_found: "Smith College", relationship_type: "employment",
  }));
});

test("Oil Companies remains a curated collection of 19 people", async ({ page }) => {
  await page.goto("./oil-companies/");
  const ids = await page.locator('main a[href*="/people/"]').evaluateAll(links =>
    [...new Set(links.map(link => link.getAttribute("href")).filter(href => href && /\/people\/[^/?]+\/$/.test(href)))],
  );
  expect(ids).toHaveLength(19);
});
