import { readFileSync, readdirSync } from "node:fs";
import { resolve } from "node:path";
import { gunzipSync } from "node:zlib";

const dist = resolve(process.env.BEFORE_OSS_DIST_DIR || "dist");
const people = JSON.parse(gunzipSync(readFileSync("src/data/generated/people.json.gz")));
const { person_entities: expected } = JSON.parse(readFileSync("public/data/stats.json", "utf8"));
const { files } = JSON.parse(readFileSync("public/data/public_build_manifest.json", "utf8"));
const snapshot = new Map(people.map((person) => [person.person_id, person]));
const redirects = Object.entries(JSON.parse(readFileSync("src/data/generated/person-redirects.json", "utf8")));
for (const [from, to] of redirects) {
  if (snapshot.has(from) || !snapshot.has(to)) throw new Error("Person redirect disagrees with the active profiles");
  const route = readFileSync(resolve(dist, "people", from, "index.html"), "utf8");
  if (!route.includes(`people/${to}/`) || !route.includes('http-equiv="refresh"')) {
    throw new Error(`Missing static redirect for former profile ${from}`);
  }
}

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
const retired = new Set(redirects.map(([from]) => from));
if (rendered.length !== expected + retired.size || rendered.some((id) => !snapshot.has(id) && !retired.has(id))) {
  throw new Error("Static site routes disagree with the released profile set");
}
console.log(`Verified ${expected.toLocaleString("en-US")} matching static profiles in ${shards.length} public shards and ${retired.size} stable former profile routes.`);
