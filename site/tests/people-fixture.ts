import { readFileSync } from "node:fs";
import { gunzipSync } from "node:zlib";

let fixtureText: string | undefined;

/** Preserve the decoded bytes expected by archived browser specifications. */
export function readPeopleSnapshotText(): string {
  fixtureText ??= gunzipSync(
    readFileSync(new URL("../src/data/generated/people.json.gz", import.meta.url)),
  ).toString("utf8");
  return fixtureText;
}
