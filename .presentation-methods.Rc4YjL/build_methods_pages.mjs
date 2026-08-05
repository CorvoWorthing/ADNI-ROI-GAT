import fs from "node:fs/promises";
import path from "node:path";
import { FileBlob, PresentationFile } from "/Users/corvoworting/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";

const workspace = "/Users/corvoworting/Documents/course/comp9444/Project/ADNI-ROI-GAT";
const tempDir = path.join(workspace, ".presentation-methods.Rc4YjL");
const source = path.join(tempDir, "template-starter.pptx");
const output = path.join(workspace, "doc", "COMP9444_GAT_Final_Presentation_with_Methods.pptx");
const figures = path.join(workspace, "outputs", "figures");
const renderDir = path.join(tempDir, "methods-render");

async function writeBlob(filePath, blob) {
  await fs.mkdir(path.dirname(filePath), { recursive: true });
  await fs.writeFile(filePath, new Uint8Array(await blob.arrayBuffer()));
}

const presentation = await PresentationFile.importPptx(await FileBlob.load(source));
console.log("stage: imported starter deck");
const snapshot = await presentation.inspect({
  kind: "slide,textbox,shape,image,notes,layout",
  maxChars: 120000,
});
const records = snapshot.ndjson.trim().split("\n").filter(Boolean).map((line) => JSON.parse(line));
console.log("stage: indexed imported elements");

function textRecord(slideNumber, oldText) {
  const match = records.find((item) => item.slide === slideNumber && item.text === oldText && item.id?.startsWith("sh/"));
  if (!match) throw new Error(`Missing text on slide ${slideNumber}: ${JSON.stringify(oldText)}`);
  return match;
}

function rewrite(slideNumber, oldText, newText) {
  presentation.resolve(textRecord(slideNumber, oldText).id).text = newText;
}

function imageRecord(slideNumber, imageName) {
  const match = records.find((item) => item.slide === slideNumber && item.kind === "image" && item.name === imageName);
  if (!match) throw new Error(`Missing image on slide ${slideNumber}: ${imageName}`);
  return match.id;
}

async function replaceWithIndependentImage(slideNumber, imageName, imagePath, alt, frame) {
  const inherited = presentation.resolve(imageRecord(slideNumber, imageName));
  const inheritedStyle = {
    geometry: inherited.geometry,
    borderRadius: inherited.borderRadius,
    rotation: inherited.rotation,
    flipHorizontal: inherited.flipHorizontal,
    flipVertical: inherited.flipVertical,
    lockAspectRatio: inherited.lockAspectRatio,
  };
  inherited.delete();
  const replacement = presentation.slides.getItem(slideNumber - 1).images.add({
    blob: await fs.readFile(imagePath),
    contentType: "image/png",
    alt,
    fit: "contain",
    position: frame,
    crop: { left: 0, top: 0, right: 0, bottom: 0 },
    ...(inheritedStyle.geometry ? { geometry: inheritedStyle.geometry } : {}),
    ...(inheritedStyle.borderRadius ? { borderRadius: inheritedStyle.borderRadius } : {}),
  });
  replacement.rotation = inheritedStyle.rotation;
  replacement.flipHorizontal = inheritedStyle.flipHorizontal;
  replacement.flipVertical = inheritedStyle.flipVertical;
  replacement.lockAspectRatio = inheritedStyle.lockAspectRatio;
}

function setNotes(slideNumber, text) {
  const slide = presentation.slides.getItem(slideNumber - 1);
  slide.speakerNotes.textFrame.setText(text);
  slide.speakerNotes.setVisible(true);
}

// Slide 9 — fixed graph topology. The two inherited image frames are resized
// only to match the aspect ratios of the two explanatory graphics.
console.log("stage: editing fixed graph page");
rewrite(9, "Shared 94 × 56 node input", "Fixed ROI Graph: Edge Design & Construction");
rewrite(9, "193", "94");
rewrite(9, "tabular ROI features", "ROI nodes");
rewrite(9, "94", "3");
rewrite(9, "fixed graph nodes", "edge types");
rewrite(9, "56", "top-4");
rewrite(9, "channels per node", "positive neighbours");
rewrite(9, "52 original channels + CN deviation (2) + bilateral difference (2)", "One fixed topology\nfor every subject");
rewrite(9, "CN reference statistics and left/right differences are calculated with train-only controls.", "Train-only correlation selects edges; GAT learns subject-specific attention.");
rewrite(9, "7", "8");
await replaceWithIndependentImage(
  9,
  "图片 21",
  path.join(figures, "roi_graph_edge_design.png"),
  "Schematic of self-loops, bilateral same-ROI links, and positive within-hemisphere correlation links.",
  { left: 42, top: 112, width: 700, height: 394 },
);
await replaceWithIndependentImage(
  9,
  "图片 22",
  path.join(figures, "roi_graph_construction_flow.png"),
  "Training-only process that builds the fixed ROI graph edge index.",
  { left: 842, top: 112, width: 178, height: 375 },
);
setNotes(9, [
  "Graph topology is shared by all subjects: 94 ROI nodes, three edge types, and positive top-4 same-hemisphere neighbours.",
  "The training ROI volumes determine which correlation edges exist; the correlation values are not reused as attention weights.",
  "",
  "[Sources]",
  "- Project implementation: notebooks/ADNI_ROI_GAT_Final_Submission.ipynb (fixed edge construction).",
  "- Project-generated figures: outputs/figures/roi_graph_edge_design.png and outputs/figures/roi_graph_construction_flow.png.",
  "[/Sources]",
].join("\n"));

// Slide 10 — one attention head.
console.log("stage: editing attention page");
rewrite(10, "Why graph-based CN / MCI / AD?", "One GAT Attention Head: Adaptive Neighbour Weighting");
rewrite(10, "Distributed ROI\nchanges", "16-D linear\nprojection");
rewrite(10, "MCI is the\nhardest class", "LeakyReLU\nedge score");
rewrite(10, "ROI-level\ninterpretation", "Incoming-edge\nsoftmax + sum");
rewrite(10, "CN", "j");
rewrite(10, "MCI", "→");
rewrite(10, "AD", "i");
rewrite(10, "2", "9");
await replaceWithIndependentImage(
  10,
  "图片 18",
  path.join(figures, "gat_single_attention_head.png"),
  "Single GAT attention head showing neighbour projection, edge scoring, incoming-edge softmax, and weighted aggregation into node i.",
  { left: 50, top: 131, width: 715, height: 392 },
);
setNotes(10, [
  "For a target ROI i, each permitted neighbour j is projected to 16 dimensions, scored, normalized across incoming neighbours, and aggregated.",
  "Purple edge width represents learned attention, so importance can differ between subjects even though the permitted graph topology is fixed.",
  "",
  "[Sources]",
  "- P. Veličković et al., Graph Attention Networks, ICLR 2018.",
  "- Project-generated figure: outputs/figures/gat_single_attention_head.png.",
  "[/Sources]",
].join("\n"));

// Slide 11 — complete classifier architecture.
console.log("stage: editing architecture page");
rewrite(11, "Why graph-based CN / MCI / AD?", "Complete GAT: 94 × 56 ROI Graph to 3 Classes");
rewrite(11, "Distributed ROI\nchanges", "2 sparse\nGAT layers");
rewrite(11, "MCI is the\nhardest class", "4 heads ×\n16-D each");
rewrite(11, "ROI-level\ninterpretation", "Mean + max\nreadout → 128-D");
rewrite(11, "CN", "94\n×56");
rewrite(11, "MCI", "2×\n64-D");
rewrite(11, "AD", "3");
rewrite(11, "2", "10");
await replaceWithIndependentImage(
  11,
  "图片 18",
  path.join(figures, "gat_model_architecture.png"),
  "Two-layer four-head GAT model with graph-level mean and max pooling followed by a three-class classifier.",
  { left: 40, top: 132, width: 735, height: 368 },
);
setNotes(11, [
  "Each sparse GAT layer uses four 16-dimensional heads, concatenated to 64 node channels. LayerNorm and ELU follow both layers; dropout is applied after the first layer.",
  "Graph-level mean and max pooling produce a 128-dimensional vector, which feeds the 128 → 64 → 3 classifier for CN, MCI, and AD.",
  "",
  "[Sources]",
  "- P. Veličković et al., Graph Attention Networks, ICLR 2018.",
  "- Project implementation: notebooks/ADNI_ROI_GAT_Final_Submission.ipynb (architecture and hyperparameters).",
  "- Project-generated figure: outputs/figures/gat_model_architecture.png.",
  "[/Sources]",
].join("\n"));

await fs.mkdir(renderDir, { recursive: true });
console.log("stage: rendering updated pages");
for (const slideNumber of [9, 10, 11]) {
  const png = await presentation.export({
    slide: presentation.slides.getItem(slideNumber - 1),
    format: "png",
    scale: 2,
  });
  await writeBlob(path.join(renderDir, `methods-slide-${String(slideNumber).padStart(2, "0")}.png`), png);
}
const montage = await presentation.export({ format: "webp", montage: true, scale: 1 });
await writeBlob(path.join(renderDir, "deck-montage.webp"), montage);

await (await PresentationFile.exportPptx(presentation)).save(output);
console.log(JSON.stringify({ output, renderDir, slideCount: presentation.slides.count }, null, 2));
