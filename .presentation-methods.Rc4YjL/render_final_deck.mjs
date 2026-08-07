import fs from "node:fs/promises";
import path from "node:path";
import { FileBlob, PresentationFile } from "/Users/corvoworting/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";

const workspace = "/Users/corvoworting/Documents/course/comp9444/Project/ADNI-ROI-GAT";
const deckPath = path.join(workspace, "doc", "COMP9444_GAT_Final_Presentation_with_Methods.pptx");
const outputDir = path.join(workspace, ".presentation-methods.Rc4YjL", "final-render");

async function writeBlob(filePath, blob) {
  await fs.mkdir(path.dirname(filePath), { recursive: true });
  await fs.writeFile(filePath, new Uint8Array(await blob.arrayBuffer()));
}

const presentation = await PresentationFile.importPptx(await FileBlob.load(deckPath));
await fs.mkdir(outputDir, { recursive: true });
for (const [index, slide] of presentation.slides.items.entries()) {
  const stem = `final-slide-${String(index + 1).padStart(2, "0")}`;
  await writeBlob(
    path.join(outputDir, `${stem}.png`),
    await presentation.export({ slide, format: "png", scale: 1 }),
  );
  const layout = await slide.export({ format: "layout" });
  await fs.writeFile(path.join(outputDir, `${stem}.layout.json`), await layout.text());
}
await writeBlob(
  path.join(outputDir, "final-montage.webp"),
  await presentation.export({ format: "webp", montage: true, scale: 1 }),
);
console.log(JSON.stringify({ slideCount: presentation.slides.count, outputDir }, null, 2));
