import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { gunzipSync } from "node:zlib";
import type { PersonProfile } from "../types";
import stats from "./generated/stats.json";

let people: PersonProfile[] | undefined;

/**
 * The site build and dev scripts run at the site root. Use a filesystem
 * read here so Vite does not embed the snapshot in a client asset.
 */
export function loadPeopleForBuild(): PersonProfile[] {
  if (people !== undefined) return people;
  const path = resolve("src/data/generated/people.json.gz");
  const decoded: unknown = JSON.parse(gunzipSync(readFileSync(path)).toString("utf8"));
  if (!Array.isArray(decoded) || decoded.length !== stats.person_entities) {
    throw new TypeError("The generated Before OSS profile snapshot does not match its coverage count.");
  }
  people = decoded as PersonProfile[];
  return people;
}
