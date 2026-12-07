import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());

function filings(box: string, name: string) {
  return people.filter(p => p.display_name === name &&
    p.source_records.some(row => row.box === box));
}

function filing(box: string, name: string) {
  const found = filings(box, name);
  expect(found).toHaveLength(1);
  return found[0];
}

test("Weiler's Army pathway and unnamed civilian teaching appear separately", async ({ page }) => {
  const p = filing("823", "Robert J Weiler");
  expect(p.identity_status).toBe("confirmed");
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "military_assignment", start_date: "1941-04-04", end_date: "1944-02",
  }));
  expect(p.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    role_title: "Teacher", relationship_type: "employment", employer_name_status: "unnamed",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main").getByText("Teacher", { exact: true }).first()).toBeVisible();
});

test("Only the linked George Weiner officer filing acquires a named civilian role", async ({ page }) => {
  const rows = filings("823", "George Weiner");
  expect(rows).toHaveLength(2);
  expect(new Set(rows.map(p => p.person_id)).size).toBe(2);
  const linked = rows.filter(p => p.other_pre_oss_affiliations.some(a =>
    a.organization_name_as_found === "Federal Works Administration"));
  expect(linked).toHaveLength(1);
  const p = linked[0];
  expect(p.identity_status).toBe("confirmed");
  expect(p.last_civilian_pre_service).toHaveLength(0);
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "military_assignment", end_date: "1942-12",
  }));
  await page.goto(`./people/${p.person_id}/`);
  await expect(page.locator("main").getByText("Federal Works Administration", { exact: false }).first()).toBeVisible();
});

test("Weigend's Sofia work is employment and his Chicago attendance is study", () => {
  const p = filing("823", "Guido G Weigend");
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ organization_name_as_found: "Esthonian Consul, Sofia", relationship_type: "employment" }),
    expect.objectContaining({ organization_name_as_found: "University of Chicago", relationship_type: "student" }),
  ]));
});

test("Weil's pre-OSS Bamberger leave does not make Macy's the same employer", () => {
  const p = filing("823", "Richard Weil Jr.");
  expect(p.immediate_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    organization_name_as_found: "L. Bamberger & Company", end_date: "1943-03-15",
  }));
  expect(p.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    organization_name_as_found: "L. Bamberger & Company",
  }));
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    relationship_type: "employment", start_date: "1928",
  }));
});

test("Weeks and Weems keep earlier-stage uncertainty after the release", () => {
  expect(filings("822", "Clair H Weeks")).toHaveLength(2);
  for (const p of filings("822", "Clair H Weeks")) {
    expect(p.identity_status).toBe("ambiguous");
    expect(p.other_pre_oss_affiliations).toHaveLength(0);
  }
  const p = filing("822", "Clarence Weems Jr.");
  expect(p.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    organization_name_as_found: "Congressional Library", relationship_type: "employment",
  }));
  expect(p.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    relationship_type: "government_assignment",
  }));
});

test("Oil Companies retains its direct route without adding unverified leads", async ({ page }) => {
  await page.goto("./oil-companies/");
  const urls = await page.locator('main a[href*="/people/"]').evaluateAll(links =>
    [...new Set(links.map(link => link.getAttribute("href"))
      .filter(href => href && /\/people\/[^/?]+\/$/.test(href)))]);
  expect(urls).toHaveLength(19);
});
