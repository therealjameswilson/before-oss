import { expect, test } from "@playwright/test";

test("Booth and Hulett display the independently documented Illinois appointments", async ({ page }) => {
  await page.goto("people/eae37257-2226-54bd-9e17-dc6d01397e48/");
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation", exact: true });
  await expect(immediate).toContainText("University of Illinois");
  await expect(immediate).toContainText("Instructor in Geography");
  await page.goto("people/88abbd50-d7f2-5225-8ef9-1ac79e8f07a8/");
  await expect(immediate).toContainText("Assistant Professor of Sociology");
  await expect(immediate).toContainText("University of Illinois");
});

test("Halperin's earlier COI assignment is separate from his Library appointment", async ({ page }) => {
  await page.goto("people/7eb52325-654b-5907-9e1b-7d8b5e31f789/");
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation", exact: true });
  await expect(immediate.getByRole("link", { name: "Library of Congress", exact: true })).toBeVisible();
  await expect(immediate).not.toContainText("functional COI assignment");
  await expect(page.getByText("Latin American analyst (functional COI assignment)", { exact: true })).toBeVisible();
});

test("a documented early teaching job and a student record remain distinct from an immediate job", async ({ page }) => {
  await page.goto("people/e1b78199-e6d3-533b-8552-2255721a5953/");
  await expect(page.getByRole("link", { name: "Harrisburg Township High School", exact: true })).toBeVisible();
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation", exact: true })).not.toContainText("Harrisburg Township High School");
  await page.goto("people/e79e6804-f985-5382-9203-5b24ba439e34/");
  await expect(page.getByRole("link", { name: "Virginia Polytechnic Institute", exact: true })).toBeVisible();
  await expect(page.getByText("Pre-law student", { exact: true })).toBeVisible();
  await expect(page.getByRole("region", { name: "Last civilian employer before service", exact: true })).not.toContainText("Virginia Polytechnic Institute");
});
