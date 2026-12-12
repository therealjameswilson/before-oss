import { expect, test } from "@playwright/test";
import type { PersonProfile } from "../src/types";
import { readPeopleSnapshotText } from "./people-fixture";

const people: PersonProfile[] = JSON.parse(readPeopleSnapshotText());

function filings(box: string, name: string) {
  return people.filter(person => person.display_name === name
    && person.source_records.some(row => row.box === box));
}

function filing(box: string, name: string) {
  const found = filings(box, name);
  expect(found).toHaveLength(1);
  return found[0];
}

test("Weyl's documented federal employment is not an immediate OSS posting", async ({ page }) => {
  const p = filing("829", "Nathaniel Weyl");
  expect(p.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    organization_name_as_found: "U.S. Board of Economic Warfare", relationship_type: "employment",
  }));
  expect(p.immediate_pre_oss_affiliations).toHaveLength(0);
  await page.goto(`./people/${p.person_id}/`);
  const last = page.getByRole("region", { name: "Last civilian employer before service" });
  await expect(last.getByRole("heading", { name: "Board of Economic Warfare", exact: true })).toBeVisible();
  await expect(last.getByText("Name in source: U.S. Board of Economic Warfare", { exact: true })).toBeVisible();
});

test("Wetterhall's cadet-officer post stays separate from Penn study and military service", () => {
  const swedish = filing("829", "Gosta C.F. Wetterhall");
  expect(swedish.other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    organization_name_as_found: "KS", role_title: "Cadet officer and instructor", relationship_type: "military_assignment",
  }));
  const penn = filing("829", "Elkins Wetherill");
  expect(penn.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ organization_name_as_found: "University of Pennsylvania", relationship_type: "student" }),
    expect.objectContaining({ organization_name_as_found: "First Troop Philadelphia Cavalry", relationship_type: "military_assignment" }),
  ]));
  expect(penn.last_civilian_pre_service).toHaveLength(0);
});

test("The Wheat cards retain their distinct categories and the Jack filings do not merge", () => {
  const jacks = filings("829", "Jack R Wheat");
  expect(jacks).toHaveLength(2);
  expect(new Set(jacks.map(p => p.person_id)).size).toBe(2);
  expect(jacks.filter(p => p.identity_status === "confirmed")).toHaveLength(1);
  const john = filing("829", "John P Wheat");
  expect(john.identity_status).toBe("confirmed");
  expect(john.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ role_title: "Bakery-products production category", relationship_type: "unknown" }),
    expect.objectContaining({ role_title: "Actor or actress category", relationship_type: "unknown" }),
  ]));
  expect(john.last_civilian_pre_service).toHaveLength(0);
});

test("Yale teaching stays qualified and cannot migrate to the other Donald Wheeler", () => {
  const p = filing("829", "Donald N Wheeler");
  expect(p.other_pre_oss_affiliations).toEqual(expect.arrayContaining([
    expect.objectContaining({ organization_name_as_found: "Yale", relationship_type: "employment", end_date: null }),
    expect.objectContaining({ organization_name_as_found: "Oxford", relationship_type: "student" }),
  ]));
  expect(filing("829", "Donald Wheeler").other_pre_oss_affiliations).toHaveLength(0);
});

test("Earlier unpublished boxes retain their resolved and unresolved distinctions", () => {
  const wennberg = filing("826", "John H Wennberg");
  expect(wennberg.identity_status).toBe("conflicting");
  expect(wennberg.other_pre_oss_affiliations).toHaveLength(0);
  const werble = filing("827", "Wallace Werble Sr.");
  expect(werble.last_civilian_pre_service).toContainEqual(expect.objectContaining({
    organization_name_as_found: "F-D-C Reports", relationship_type: "self_employment",
  }));
  expect(filing("828", "Guy Westmacott").other_pre_oss_affiliations).toContainEqual(expect.objectContaining({
    role_title: "Captain in the Reserve of Officers", relationship_type: "military_assignment",
  }));
});

test("The direct Oil Companies page keeps only the documented group", async ({ page }) => {
  await page.goto("./oil-companies/");
  const urls = await page.locator('main a[href*="/people/"]').evaluateAll(links =>
    [...new Set(links.map(link => link.getAttribute("href"))
      .filter(href => href && /\/people\/[^/?]+\/$/.test(href)))]);
  expect(urls).toHaveLength(19);
});
