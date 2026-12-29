import { readPeopleSnapshotText } from "./people-fixture";
import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

type Person = { person_id: string };
const firstPerson = (
  JSON.parse(
    readPeopleSnapshotText(),
  ) as Person[]
)[0];

for (const route of [
  "",
  "people/",
  "oil-companies/",
  `people/${firstPerson.person_id}/`,
  "organizations/",
  "organizations/7fe1f71a-6ae9-5437-812e-946a18e377a4/",
  "analysis/",
  "methodology/",
  "sources/",
  "downloads/",
]) {
  test(`no serious axe violations on /${route}`, async ({ page }) => {
    // The full directory renders thousands of cards in one document. Give axe
    // time on shared runners without excluding any cards, viewports or rules.
    if (route === "organizations/") test.setTimeout(150_000);
    const response = await page.goto(`./${route}`);
    expect(response?.status(), `Expected a rendered page at /${route}`).toBe(200);
    if (route === "people/") {
      await expect(page.getByText(/results/)).toBeVisible({ timeout: 30_000 });
    }
    const results = await new AxeBuilder({ page })
      .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"])
      // Return only violations so axe does not serialize every passing or
      // inapplicable node back through the browser protocol on mobile runs.
      .options({ resultTypes: ["violations"] })
      .analyze();
    expect(
      results.violations.filter((item) =>
        ["serious", "critical"].includes(item.impact ?? ""),
      ),
    ).toEqual([]);
  });
}
