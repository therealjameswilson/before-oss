import { readFileSync, readdirSync } from "node:fs";
import { resolve } from "node:path";
import { gunzipSync } from "node:zlib";

const dist = resolve(process.env.BEFORE_OSS_DIST_DIR || "dist");
const people = JSON.parse(gunzipSync(readFileSync("src/data/generated/people.json.gz")));
const { person_entities: expected } = JSON.parse(readFileSync("public/data/stats.json", "utf8"));
const { files } = JSON.parse(readFileSync("public/data/public_build_manifest.json", "utf8"));
const snapshot = new Map(people.map((person) => [person.person_id, person]));

if (people.length !== expected || snapshot.size !== expected) {
  throw new Error(`Invalid snapshot: expected ${expected} unique public profiles`);
}

const seen = new Set();
const shards = files.filter(({ path }) => /^data\/people\/[^/]+\.json$/.test(path));
for (const { path } of shards) {
  for (const person of JSON.parse(readFileSync(resolve("public", path), "utf8"))) {
    const id = person.person_id;
    if (seen.has(id) || JSON.stringify(snapshot.get(id)) !== JSON.stringify(person)) {
      throw new Error(`Public shard disagrees with the build snapshot for ${id}`);
    }
    seen.add(id);
  }
}
if (seen.size !== expected) throw new Error("Public shards omit profiles");

const rendered = readdirSync(resolve(dist, "people"), { withFileTypes: true })
  .filter((file) => file.isDirectory())
  .map((file) => file.name);
if (rendered.length !== expected || rendered.some((id) => !snapshot.has(id))) {
  throw new Error("Static site routes disagree with the released profile set");
}
console.log(`Verified ${expected.toLocaleString("en-US")} matching static profiles in ${shards.length} public shards.`);
