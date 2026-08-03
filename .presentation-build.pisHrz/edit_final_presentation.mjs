import fs from "node:fs/promises";
import { FileBlob, PresentationFile } from "/Users/corvoworting/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs";

const workDir = "/Users/corvoworting/Documents/course/comp9444/Project/ADNI-ROI-GAT/.presentation-build.pisHrz";
const source = `${workDir}/template-starter.pptx`;
const output = "/Users/corvoworting/Documents/course/comp9444/Project/ADNI-ROI-GAT/doc/COMP9444_GAT_Final_Presentation.pptx";
const renderDir = `${workDir}/final-render`;

async function writeBlob(path, blob) {
  await fs.mkdir(new URL(".", `file://${path}`).pathname, { recursive: true }).catch(() => {});
  await fs.writeFile(path, new Uint8Array(await blob.arrayBuffer()));
}

const presentation = await PresentationFile.importPptx(await FileBlob.load(source));
const snapshot = await presentation.inspect({
  kind: "slide,textbox,shape,image,table,chart,notes,layout",
  maxChars: 120000,
});
const records = snapshot.ndjson.trim().split("\n").filter(Boolean).map((line) => JSON.parse(line));

function getTextRecord(slideNumber, oldText) {
  const record = records.find((item) => item.slide === slideNumber && item.text === oldText && item.id?.startsWith("sh/"));
  if (!record) throw new Error(`Missing text on slide ${slideNumber}: ${oldText}`);
  return record;
}

function rewrite(slideNumber, oldText, newText) {
  const target = presentation.resolve(getTextRecord(slideNumber, oldText).id);
  target.text = newText;
}

function remove(slideNumber, oldText) {
  const target = presentation.resolve(getTextRecord(slideNumber, oldText).id);
  target.delete();
}

function setNotes(slideNumber, text) {
  presentation.slides.getItem(slideNumber - 1).speakerNotes.textFrame.setText(text);
}

// Slide 1 — title.
rewrite(1, "Graph Attention Network for Alzheimer's Disease Stage Classification Using ADNI FreeSurfer-Derived Brain ROI Features", "Graph Attention Network for\nCN / MCI / AD Classification\nwith Fixed ADNI ROI Graphs");
rewrite(1, "Team: We need more GPUs", "Validation results");
rewrite(1, "Juchi He (z5618016)\nYihan Zhang（Z5638786）\nYuwen Zhang （z5671620）\nZongdian Han （z5549502）\nShirui Liu (z5558276)", "Team: We need more GPUs\nJuchi He · Yihan Zhang · Yuwen Zhang\nZongdian Han · Shirui Liu");
setNotes(1, "Opening: state that standard GAT is the selected primary neural model.\n\nThis deck reports validation evidence only; the blind test is intentionally not shown because it has not been run.");

// Slide 2 — problem.
rewrite(2, "AD progression involves distributed brain changes", "Why graph-based CN / MCI / AD?");
rewrite(2, "Distributed changes", "Distributed ROI\nchanges");
rewrite(2, "Subtle MCI signals", "MCI is the\nhardest class");
rewrite(2, "ROI-level interpretation", "ROI-level\ninterpretation");
rewrite(2, "CN", "CN");
rewrite(2, "MCI", "MCI");
rewrite(2, "AD", "AD");
remove(2, "Image: Wikimedia Commons, Alzheimer's disease brain comparison");
remove(2, "Presenter: Alan Blair");
setNotes(2, "The task is three-class stage classification, not causal inference.\n\n[Sources]\n- Alzheimer’s Disease Neuroimaging Initiative (ADNI), https://adni.loni.usc.edu/\n- Template-provided brain comparison image attributed in the source deck to Wikimedia Commons.\n[/Sources]");

// Slide 3 — graph representation.
rewrite(3, "ROI graphs make the project feasible and interpretable", "Why a fixed ROI graph?");
rewrite(3, "Raw 3D MRI\ncomplex preprocessing\nharder to explain", "Structural MRI\nFreeSurfer processing\nROI measurements");
rewrite(3, "ADNI FreeSurfer\nROI features", "94 fixed ROI nodes\n47 per hemisphere");
rewrite(3, "ROI Graph\nregion meaning\nbrain-region relations", "Fixed graph\nself + bilateral +\ntraining covariance edges");
rewrite(3, "MRI and ROI graph images: Wikimedia Commons and project template assets", "Fixed node semantics make model outputs easier to audit.");
remove(3, "Presenter: Alan Blair");
setNotes(3, "Every subject uses the same node order. The graph is a fixed modeling scaffold; it is not an individual connectome.\n\n[Sources]\n- B. Fischl, “FreeSurfer,” NeuroImage, 2012.\n- R. S. Desikan et al., “An automated labeling system…,” NeuroImage, 2006.\n[/Sources]");

// Slide 4 — evaluation principles.
rewrite(4, "Prior work supports ROI extraction and fair evaluation", "Credible comparison needs controls");
rewrite(4, "The literature motivates a path from reliable anatomical ROI extraction to graph-based reasoning.", "The final comparison isolates aggregation mechanisms instead of changing the information available to each neural model.");
rewrite(4, "Fischl\n2012", "Train-only\nstatistics");
rewrite(4, "FreeSurfer", "CN references");
rewrite(4, "Desikan\n2006", "Fixed ROI\nidentity");
rewrite(4, "ROI atlas", "94 nodes");
rewrite(4, "Wen\n2020", "Subject-level\nsplit");
rewrite(4, "Fair split", "No test\nselection");
rewrite(4, "Liu\n2018", "Matched\n56-D input");
rewrite(4, "Local ROI", "Same graph");
rewrite(4, "Zhang\n2023", "Three\nseeds");
rewrite(4, "Graph model", "Macro-F1");
rewrite(4, "Design implication", "Design implication");
rewrite(4, "Use subject-level splits, compare simple baselines, and treat attention as model evidence.", "Freeze inputs, graph construction, seeds, and checkpoints before the one blind-test handoff.");
remove(4, "Presenter: Fatemeh Morgani");
setNotes(4, "This slide defines the validity controls, not a performance result.\n\n[Sources]\n- J. Wen et al., “Convolutional neural networks for classification of Alzheimer’s disease: Overview and reproducible evaluation,” Medical Image Analysis, 2020.\n- P. Veličković et al., “Graph Attention Networks,” ICLR, 2018.\n[/Sources]");

// Slide 5 — data pipeline.
rewrite(5, "ADNI tables provide labels, demographics, and ROI features", "One scan per subject");
rewrite(5, "Image_Analyses.zip\nFreeSurfer ROI\nMUSE ROI", "FreeSurfer ROI\nmeasurements");
rewrite(5, "Data package\nDXSUM labels\nPTDEMOG fields", "Diagnosis labels\nCN / MCI / AD");
rewrite(5, "Merge key\nRID + VISCODE2", "Subject-level\nfirst scan");
rewrite(5, "Model-ready table\nROI features + label\n+ quality fields", "Frozen model table\nROI features + label\n+ split");
rewrite(5, "Main task labels: CN, MCI, AD", "No age, sex, education, or other clinical covariates are used.");
remove(5, "Presenter: Hao Xue");
setNotes(5, "The project uses structural ROI features and diagnostic labels only.\n\n[Sources]\n- Alzheimer’s Disease Neuroimaging Initiative (ADNI), https://adni.loni.usc.edu/\n[/Sources]");

// Slide 6 — train/validation scope.
rewrite(6, "The current data is large enough for supervised learning", "Frozen development split");
rewrite(6, "8,519", "1,932");
rewrite(6, "labeled visits", "training subjects");
rewrite(6, "2,760", "414");
rewrite(6, "model-ready subjects", "validation subjects");
rewrite(6, "3", "3");
rewrite(6, "classes: CN, MCI, AD", "classes: CN, MCI, AD");
rewrite(6, "Chart generated from local ADNI FreeSurfer and DXSUM merge.", "Background charts show source visits; cards define the frozen development split. Test rows remain unloaded.");
remove(6, "Presenter: Hao Xue");
setNotes(6, "Validation class counts: CN 181, MCI 174, AD 59. Training class counts: CN 845, MCI 812, AD 275. The test set is not loaded in the normal validation run.");

// Slide 7 — features.
rewrite(7, "FreeSurfer features map naturally to ROI node attributes", "Shared 94 × 56 node input");
rewrite(7, "193", "193");
rewrite(7, "harmonized ROI columns", "tabular ROI features");
rewrite(7, "94", "94");
rewrite(7, "volume-like columns", "fixed graph nodes");
rewrite(7, "70", "56");
rewrite(7, "thickness columns", "channels per node");
rewrite(7, "Example nodes: hippocampus, amygdala, entorhinal cortex, ventricle", "52 original channels + CN deviation (2) + bilateral difference (2)");
rewrite(7, "Figures generated from local FreeSurfer ROI table.", "CN reference statistics and left/right differences are calculated with train-only controls.");
remove(7, "Presenter: Jingying Gao");
setNotes(7, "The shared 56-dimensional node tensor is the fairness control for the direct neural comparison. CN reference means and standard deviations come only from training CN subjects.");

// Slide 8 — standard GAT.
rewrite(8, "Each subject visit becomes one graph", "Standard GAT on a fixed graph");
rewrite(8, "Subject visit", "Subject\nfeatures");
rewrite(8, "ROI nodes", "94 ROI\nnodes");
rewrite(8, "Brain graph", "Fixed graph\n3 edge types");
rewrite(8, "CN / MCI / AD", "CN / MCI / AD\nlogits");
rewrite(8, "Hippocampus", "Self");
rewrite(8, "Entorhinal", "Bilateral");
rewrite(8, "Amygdala", "Covariance");
rewrite(8, "Ventricle", "ROI node");
rewrite(8, "Graph_i = (V, E, X, y)", "GAT: two layers · four heads");
rewrite(8, "V: ROIs    E: brain-region links    X: structural features    y: diagnosis", "LayerNorm · ELU · dropout · mean/max graph pooling");
remove(8, "Presenter: Jingying Gao");
setNotes(8, "Attention is normalized over incoming edges for each destination ROI. It supports adaptive neighbor weighting, not causal interpretation.\n\n[Sources]\n- P. Veličković et al., “Graph Attention Networks,” ICLR, 2018.\n[/Sources]");

// Slide 9 — comparison scopes.
rewrite(9, "We compare baselines with GCN, GAT, and GATv2", "Two comparison scopes");
rewrite(9, "Flattened ROI\nfeatures", "193 ROI\nfeatures");
rewrite(9, "Baseline\nLR / RF / MLP", "Tabular reference\nSVM / RF / XGBoost");
rewrite(9, "ROI graph", "Shared graph\n94 × 56 nodes");
rewrite(9, "GCN\nGAT\nGATv2", "MLP · GNN · GCN\nGraphSAGE · GAT");
rewrite(9, "Global pooling", "Common\ntraining protocol");
rewrite(9, "Class probabilities\nCN / MCI / AD", "Validation metrics\nMacro-F1 · MCI F1");
rewrite(9, "Same RID-level split for all models", "Direct neural table: same 94 × 56 input and fixed graph. Tabular models remain a separate 193-feature reference.");
remove(9, "Presenter: Zahra Donyavi");
setNotes(9, "Matched neural comparison: GAT, MLP, parameter-matched MLP, GNN, GCN, and GraphSAGE share the same 94 × 56 tensor. Tabular SVM/RF/XGBoost use 193 ROI columns and are not a mechanism ranking.\n\n[Sources]\n- W. Hamilton, R. Ying, and J. Leskovec, “Inductive Representation Learning on Large Graphs,” NeurIPS, 2017.\n- P. Veličković et al., “Graph Attention Networks,” ICLR, 2018.\n[/Sources]");

// Slide 10 — result and boundaries.
rewrite(10, "The main risks are leakage, imbalance, and over-claiming", "GAT selected; test locked");
rewrite(10, "Data leakage", "Primary result");
rewrite(10, "Split by RID", "GAT: 0.6355 ± 0.0046");
rewrite(10, "Class imbalance", "Direct neural result");
rewrite(10, "Balanced metrics", "GAT > GNN / MLP / GCN / SAGE");
rewrite(10, "ROI naming", "MCI remains difficult");
rewrite(10, "Start with core ROIs", "Report class-level metrics");
rewrite(10, "Attention limits", "Final test status");
rewrite(10, "Report model focus, not causality", "Not executed — no test-set claim");
remove(10, "Risk");
remove(10, "Control");
remove(10, "Presenter: Zahra Donyavi");
remove(10, "10");
setNotes(10, "Local project evidence: runtime_outputs/gat_validation_optimization_v1/neural_validation_summary.csv. GAT validation Macro-F1 is 0.6354721012 ± 0.0046166601 across seeds 1, 42, and 2026. Blind-test outputs do not exist because RUN_FINAL_TEST remains false.");

// Slide 11 — conclusion.
rewrite(11, "The proposal is feasible, testable, and interpretable", "GAT selected for final testing");
rewrite(11, "Feasible\nADNI ROI features are already available", "Fair\nShared 94 × 56 neural input");
rewrite(11, "Testable\nBaselines and GNNs use the same RID split", "Selected\nHighest matched-input validation Macro-F1");
rewrite(11, "Interpretable\nAttention highlights candidate ROI patterns", "Bounded\nNo blind-test result yet");
rewrite(11, "Minimum viable project", "One valid next step");
rewrite(11, "MLP", "Freeze");
rewrite(11, "GCN", "Handoff");
rewrite(11, "GATv2", "Run once");
rewrite(11, "ROI ranking", "Report all outputs");
rewrite(11, "Questions", "Questions");
rewrite(11, "COMP9444 Project Proposal", "Validation report · protected blind-test handoff");
remove(11, "11");
setNotes(11, "Close with the distinction between selection and generalization: GAT is selected by validation, but the next empirical conclusion must come from the one frozen blind-test run.\n\nLocal project evidence: frozen_validation_configs.json and classical_frozen_configs.csv.");

await fs.mkdir(renderDir, { recursive: true });
for (let i = 0; i < presentation.slides.items.length; i += 1) {
  const slide = presentation.slides.getItem(i);
  const stem = `slide-${String(i + 1).padStart(2, "0")}`;
  await writeBlob(`${renderDir}/${stem}.png`, await presentation.export({ slide, format: "png", scale: 1 }));
  await fs.writeFile(`${renderDir}/${stem}.layout.json`, await (await slide.export({ format: "layout" })).text());
}
await writeBlob(`${renderDir}/montage.webp`, await presentation.export({ format: "webp", montage: true, scale: 1 }));
const pptx = await PresentationFile.exportPptx(presentation);
await pptx.save(output);
await fs.writeFile(`${workDir}/final_presentation_inspect.ndjson`, (await presentation.inspect({ kind: "slide,textbox,shape,image,table,chart,notes,layout", maxChars: 120000 })).ndjson);
console.log(output);
