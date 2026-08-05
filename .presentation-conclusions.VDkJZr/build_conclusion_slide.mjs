import fs from "node:fs/promises";
import path from "node:path";
import { FileBlob, PresentationFile } from "/Users/corvoworting/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";

const workspace = "/Users/corvoworting/Documents/course/comp9444/Project/ADNI-ROI-GAT";
const tempDir = path.join(workspace, ".presentation-conclusions.VDkJZr");
const source = path.join(tempDir, "template-starter.pptx");
const output = path.join(workspace, "doc", "COMP9444_GAT_Final_Presentation_Conclusion.pptx");
const renderDir = path.join(tempDir, "final-render");

async function writeBlob(filePath, blob) {
  await fs.mkdir(path.dirname(filePath), { recursive: true });
  await fs.writeFile(filePath, new Uint8Array(await blob.arrayBuffer()));
}

const presentation = await PresentationFile.importPptx(await FileBlob.load(source));
const snapshot = await presentation.inspect({
  kind: "slide,textbox,shape,image,notes,layout",
  maxChars: 140000,
});
const records = snapshot.ndjson.trim().split("\n").filter(Boolean).map((line) => JSON.parse(line));

function getTextRecord(slideNumber, oldText) {
  const record = records.find((item) => item.slide === slideNumber && item.text === oldText && item.id?.startsWith("sh/"));
  if (!record) throw new Error(`Missing text on slide ${slideNumber}: ${JSON.stringify(oldText)}`);
  return record;
}

function rewrite(slideNumber, oldText, newText) {
  presentation.resolve(getTextRecord(slideNumber, oldText).id).text = newText;
}

// Slide 16 — conclusion: attention is auditable and testable, but not itself a clinical explanation.
rewrite(16, "Summary and Next Steps", "Conclusion: Auditable Attention, Clinical Boundaries");
rewrite(
  16,
  "The result supports GAT selection, with clear limitations and a controlled next step.\n",
  "Fixed ROI anatomy supports review; attention is a hypothesis, not clinical proof.",
);
rewrite(
  16,
  "Fair\n• Subject-level split\n• Train-only statistics\n• Shared 94 × 56 input",
  "Auditable\n• Named ROIs\n• Fixed permitted edges\n• Subject-specific α",
);
rewrite(
  16,
  "Selected\n• Highest matched-input validation Macro-F1\n• GAT: 0.6355 ± 0.0046\n",
  "Testable\n• Rank ROIs / edges\n• Test stability\n• Compare ablations",
);
rewrite(
  16,
  "Bounded\nValidation evidence only\nNo clinical or causal claim\n",
  "Bounded\n• Not causality\n• Not standalone diagnosis\n• Validation evidence only",
);
rewrite(16, "One valid next step", "Medical feasibility requires");
rewrite(16, "Freeze", "External\ncohorts");
rewrite(16, "Controlled evaluation", "Site\nharmonisation");
rewrite(16, "Report all outputs", "Calibrate &\ncheck subgroups");
rewrite(16, "Error analysis", "Clinical\nreview");

const conclusionSlide = presentation.slides.getItem(15);
conclusionSlide.speakerNotes.textFrame.setText([
  "Conclusion: the fixed graph exposes the permitted anatomical message routes, while attention provides a subject-specific, model-derived ranking over those routes.",
  "Do not interpret alpha values as causal disease mechanisms or as sufficient clinical explanations. They should be audited with seed/fold stability tests, ablations, and clinician review.",
  "The project reports internal validation evidence only. Any future medical use must first show external multi-site generalisation, site harmonisation, calibration, subgroup performance, and prospective clinical review.",
  "",
  "[Sources]",
  "- Jain S, Wallace BC. Attention is not Explanation. NAACL 2019. https://aclanthology.org/N19-1357/",
  "- Jin D, et al. Generalizable, Reproducible, and Neuroscientifically Interpretable Imaging Biomarkers for Alzheimer's Disease. Advanced Science, 2020. https://pubmed.ncbi.nlm.nih.gov/32714766/",
  "- Wen J, et al. Convolutional neural networks for classification of Alzheimer's disease: Overview and reproducible evaluation. Medical Image Analysis, 2020. https://pubmed.ncbi.nlm.nih.gov/32417716/",
  "- van der Voort SR, et al. Cross-cohort generalizability of deep and conventional machine learning for MRI-based diagnosis and prediction of Alzheimer's disease. NeuroImage: Clinical, 2021. https://pmc.ncbi.nlm.nih.gov/articles/PMC8203808/",
  "[/Sources]",
].join("\n"));
conclusionSlide.speakerNotes.setVisible(true);

await fs.mkdir(renderDir, { recursive: true });
for (const [index, slide] of presentation.slides.items.entries()) {
  const stem = `final-slide-${String(index + 1).padStart(2, "0")}`;
  await writeBlob(path.join(renderDir, `${stem}.png`), await presentation.export({ slide, format: "png", scale: 1 }));
  const layout = await slide.export({ format: "layout" });
  await fs.writeFile(path.join(renderDir, `${stem}.layout.json`), await layout.text());
}
await writeBlob(path.join(renderDir, "final-montage.webp"), await presentation.export({ format: "webp", montage: true, scale: 1 }));
await (await PresentationFile.exportPptx(presentation)).save(output);
console.log(JSON.stringify({ output, slideCount: presentation.slides.count, renderDir }, null, 2));
