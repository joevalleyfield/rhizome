// Extracts the mermaid block from schema/ARCHITECTURE.md and renders it to SVG.

const fs = require("fs");
const path = require("path");
const { execSync } = require("child_process");

const mdPath = path.join(__dirname, "..", "schema", "ARCHITECTURE.md");
const mmdPath = path.join(__dirname, "..", "schema", "ARCHITECTURE.mmd");
const svgPath = path.join(__dirname, "..", "schema", "ARCHITECTURE.svg");

const content = fs.readFileSync(mdPath, "utf-8");
const match = content.match(/```mermaid\s*([\s\S]*?)```/m);
if (!match) {
  throw new Error("No mermaid block found in schema/ARCHITECTURE.md");
}

const mermaid = match[1].trim() + "\n";
fs.writeFileSync(mmdPath, mermaid, "utf-8");

execSync(`npx mmdc -i ${mmdPath} -o ${svgPath}`, { stdio: "inherit" });
console.log("Rendered architecture diagram to", svgPath);
