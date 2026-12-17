import fs from "node:fs";
import { instance } from "@viz-js/viz";
const viz = await instance();
const source = fs.readFileSync(0, "utf8");
const result = viz.render(source, {format: "json0", engine: "dot"});
for (const issue of result.errors ?? []) {
    process.stderr.write(String(issue.message ?? issue) + "\n");
}
if (result.status !== "success") process.exit(1);
process.stdout.write(result.output);
