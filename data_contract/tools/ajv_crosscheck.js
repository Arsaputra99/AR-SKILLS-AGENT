// Optional second opinion with Ajv 6 (a draft-07 engine). The keywords used by these schemas behave
// the same in draft-07 and 2020-12 (no $ref has sibling keywords), so verdicts are comparable.
// This is NOT a 2020-12 meta-schema validation. stdin: [[schema_name, document, expected_valid], ...]
const fs = require("fs"), path = require("path");
const Ajv = require("ajv");
const ajv = new Ajv({ allErrors: true, schemaId: "$id" });
const dir = path.join(__dirname, "..", "schemas");
const all = fs.readdirSync(dir).filter(f => f.endsWith(".schema.json"))
  .map(f => JSON.parse(fs.readFileSync(path.join(dir, f), "utf8")));
all.forEach(s => { delete s.$schema; ajv.addSchema(s); });
all.forEach(s => ajv.getSchema(s.$id));
const cases = JSON.parse(fs.readFileSync(0, "utf8"));
let wrong = 0;
for (const [name, doc, valid] of cases)
  if (ajv.validate("urn:arsk:schema:1:" + name, doc) !== valid) { wrong++; console.log("MISMATCH", name, valid); }
console.log(`schemas compiled: ${all.length}; documents compared: ${cases.length}; mismatches: ${wrong}`);
process.exit(wrong ? 1 : 0);
