import { expect, test } from "@playwright/test";

test("a qualified Army work category is not an employer or a documented OSS transition", async ({ page }) => {
  await page.goto("people/7199f8ea-c7ae-5fbf-bd15-2f736f872436/");
  const other = page.getByRole("region", { name: "Other documented affiliations and occupations" });
  await expect(other).toContainText("Waiting tables, except in a private household");
  await expect(other).toContainText("medium · qualified lead");
  await expect(other).toContainText("Recorded 1943-02-06; actual dates unknown");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" }).getByRole("article")).toHaveCount(0);
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" }).getByRole("article")).toHaveCount(0);
});

test("Army student category does not imply a named school", async ({ page }) => {
  await page.goto("people/3a2ea6f1-7c4f-55eb-9a27-66acff22d7fe/");
  const other = page.getByRole("region", { name: "Other documented affiliations and occupations" });
  await expect(other).toContainText("Student category (institution not identified)");
  await expect(other.getByRole("heading", { name: "Student category (institution not identified)" }).getByRole("link")).toHaveCount(0);
});

test("a spelling discrepancy does not publish a candidate's Army occupation", async ({ page }) => {
  await page.goto("people/b3c55b1e-85f1-5fe8-a24e-22a090b4b771/");
  await expect(page.getByRole("heading", { name: "John L Calvocressi", exact: true })).toBeVisible();
  await expect(page.getByRole("heading", { name: "No publishable pre-OSS affiliation is recorded yet" })).toBeVisible();
  await expect(page.getByText(/police|detective/i)).toHaveCount(0);
});

test("Virginia Hall has a direct file-unit citation without a complete-file review claim", async ({ page }) => {
  await page.goto("people/d66cd8d4-b1c4-5dff-9432-a69a90e7caa4/");
  await expect(page.getByRole("link", { name: "NAID 2174818" })).toHaveAttribute("href", "https://catalog.archives.gov/id/2174818");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).toContainText("Special Operations Executive");
  await expect(page.getByRole("region", { name: "Evidence and citations" }).getByRole("heading", {
    name: /two selected documents; this is not inspection of the complete jacket/,
  })).toBeVisible();
});
