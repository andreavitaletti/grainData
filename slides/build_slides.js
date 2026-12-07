const pptxgen = require("pptxgenjs");
const { applyTheme } = require("/home/andrea/.claude/skills/synced/54fcbdc4-2100-4dc3-8c15-d0fe52abb9ab_0a6f73f7-e22c-46bc-907b-66d94f7ec489/pptx/scripts/apply_theme.js");

const THEME = {
  name: "Rice",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1E2A2F", lt1: "FFFFFF", dk2: "24402F", lt2: "EEF2EC",
    accent1: "C98A12", accent2: "B3362B", accent3: "5E8C3A", accent4: "6B5B8E",
    accent5: "7D8B84", accent6: "2F6D8A", hlink: "2F6D8A", folHlink: "6B5B8E",
  },
};
const HX = THEME.colors;
const OUT = process.argv[2] || "deck.pptx";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "The importance of data in computational gastronomy";
pres.author = "Andrea Vitaletti";
const C = pres.SchemeColor;
const GOLD = C.accent1, RED = C.accent2, GREEN = C.accent3, PURPLE = C.accent4, GREY = C.accent5, BLUE = C.accent6;
const DARK = C.text2, INK = C.text1, TINT = C.background2, WHITE = C.background1;
const FOOT = "The importance of data in computational gastronomy";

// ---------- layouts ----------
pres.defineSlideMaster({
  title: "DARK",
  background: { color: HX.dk2 },
  objects: [],
});
pres.defineSlideMaster({
  title: "SECTION",
  background: { color: HX.dk2 },
  objects: [],
  slideNumber: { x: 12.3, y: 7.0, w: 0.5, h: 0.3, fontSize: 9, color: "FFFFFF", align: "right" },
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: "FFFFFF" },
  objects: [
    { text: { text: FOOT, options: { x: 0.6, y: 7.0, w: 8, h: 0.3, fontSize: 9, color: GREY, margin: 0 } } },
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.4, w: 12.13, h: 0.9, fontSize: 32, bold: true, color: DARK, fontFace: "Cambria", align: "left", valign: "middle", margin: 0 }, text: "Title" } },
  ],
  slideNumber: { x: 12.23, y: 7.0, w: 0.5, h: 0.3, fontSize: 9, color: GREY, align: "right" },
});

// ---------- helpers ----------
let sec = "Introduction";
const added = new Set();
function slideIn(master) { if (!added.has(sec)) { pres.addSection({ title: sec }); added.add(sec); } return pres.addSlide({ masterName: master, sectionTitle: sec }); }
function content(title, notes) {
  const s = slideIn("CONTENT");
  s.addText(title, { placeholder: "title" });
  if (notes) s.addNotes(notes);
  return s;
}
function T(s, text, x, y, w, h, o = {}) {
  s.addText(text, Object.assign({ x, y, w, h, fontSize: 14, color: INK, margin: 0, valign: "top", isTextBox: true }, o));
}
function card(s, x, y, w, h, fill = TINT) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { type: "none" }, rectRadius: 0.08 });
}
function pill(s, text, x, y, w, h, fill, o = {}) {
  s.addText(text, Object.assign({
    shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: h / 2, x, y, w, h, fill: { color: fill }, line: { type: "none" },
    color: WHITE, bold: true, fontSize: 12, align: "center", valign: "middle", margin: 2,
  }, o));
}
function node(s, text, x, y, w, h, fill, o = {}) {
  s.addText(text, Object.assign({
    shape: pres.shapes.ROUNDED_RECTANGLE, rectRadius: 0.08, x, y, w, h, fill: { color: fill }, line: { type: "none" },
    color: WHITE, bold: true, fontSize: 13, align: "center", valign: "middle", margin: 3,
  }, o));
}
function line(s, x1, y1, x2, y2, o = {}) {
  const ln = { color: o.color || HX.accent5, width: o.width || 1.25 };
  if (o.arrow !== false) ln.endArrowType = "triangle";
  if (o.dash) ln.dashType = o.dash;
  s.addShape(pres.shapes.LINE, {
    x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.max(Math.abs(x2 - x1), 0.001), h: Math.max(Math.abs(y2 - y1), 0.001),
    flipH: x2 < x1, flipV: y2 < y1, line: ln,
  });
}
function edgeLabel(s, text, x, y, w, o = {}) {
  T(s, text, x, y, w, 0.25, Object.assign({ fontSize: 10, color: GREY, italic: true, align: "center", valign: "middle" }, o));
}
function numCircle(s, n, x, y, fill, d = 0.42) {
  s.addText(String(n), { shape: pres.shapes.OVAL, x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" }, color: WHITE, bold: true, fontSize: 13, align: "center", valign: "middle", margin: 0 });
}
const AX = { catAxisLabelColor: HX.dk1, valAxisLabelColor: HX.dk1, catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", catAxisLabelFontSize: 10, valAxisLabelFontSize: 10, dataLabelFontFace: "+mn-lt", dataLabelFontSize: 10, dataLabelColor: HX.dk1, titleFontFace: "+mn-lt", titleFontSize: 12, titleColor: HX.dk1, legendFontFace: "+mn-lt", legendFontSize: 10, legendColor: HX.dk1 };
function barH(s, title, labels, values, colors, x, y, w, h, o = {}) {
  s.addChart(pres.charts.BAR, [{ name: title, labels, values }], Object.assign({
    x, y, w, h, barDir: "bar", showTitle: true, title, showValue: true, dataLabelPosition: "outEnd",
    chartColors: colors, showLegend: false, valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    catAxisOrientation: "maxMin", barGapWidthPct: 45, catAxisLineShow: false,
  }, AX, o));
}

// =====================================================================
// 1. Title
// =====================================================================
{
  const s = slideIn("DARK");
  T(s, "The importance of data in computational gastronomy", 0.6, 1.7, 7.6, 2.3, { fontFace: "Cambria", fontSize: 40, bold: true, color: WHITE, valign: "bottom" });
  T(s, "A case study: rice in Italian and Korean cuisine", 0.6, 4.2, 7.6, 0.5, { fontSize: 20, color: WHITE });
  T(s, "Andrea Vitaletti · Sapienza University of Rome", 0.6, 4.85, 7.6, 0.4, { fontSize: 14, color: WHITE });
  const stats = [["468", "rice recipes"], ["28", "rice cultivars"], ["~44k", "RDF triples"]];
  stats.forEach(([n, l], i) => {
    pill(s, n, 8.9, 1.55 + i * 1.45, 1.55, 0.78, GOLD, { fontSize: 24 });
    T(s, l, 10.65, 1.55 + i * 1.45, 2.2, 0.78, { fontSize: 15, color: WHITE, valign: "middle" });
  });
  s.addNotes("Welcome. The thesis of this talk is simple: in computational gastronomy the data is the hard part, and most of the value is created while building it. I will make the point with one concrete dataset on rice in Italian and Korean cuisine: 468 rice recipes, 28 rice cultivars linked to phenotype and genotype data, and an ontology that ties them together in a knowledge graph of about 44 thousand triples.");
}

// =====================================================================
// 2. Computational gastronomy runs on data
// =====================================================================
{
  const s = content("Computational gastronomy runs on data", "Every application of computational gastronomy, from flavour pairing to substitution to generative recipes, ultimately learns from data. But culinary knowledge is scattered, heterogeneous, multilingual and incomplete. These four problems are not side issues: they decide which questions we can answer.");
  T(s, [
    { text: "Pairing, substitution, recommendation and recipe generation all learn from data", options: { bullet: true, breakLine: true, paraSpaceAfter: 8 } },
    { text: "Culinary knowledge is not in one place: it lives in recipe sites, cookbooks, agronomic sheets and genomic databases", options: { bullet: true, breakLine: true, paraSpaceAfter: 14 } },
    { text: "The model is only as good as the data: ", options: { bold: true } },
    { text: "what we can ask depends on what we collected and how we connected it" },
  ], 0.6, 1.6, 5.4, 4.5, { fontSize: 16 });
  const cards = [
    ["Scattered", GREEN, "Thousands of pages across sites that were never meant to be joined"],
    ["Heterogeneous", GREEN, "Popular blogs vs. traditional collections; detailed vs. terse"],
    ["Multilingual", GREEN, "Italian, English, Korean names for the same concept"],
    ["Incomplete", RED, "“Riso” or “rice” without saying which one"],
  ];
  cards.forEach(([h, col, b], i) => {
    const x = 6.6 + (i % 2) * 3.15, y = 1.6 + Math.floor(i / 2) * 2.45;
    card(s, x, y, 2.95, 2.2);
    pill(s, h, x + 0.25, y + 0.25, 1.75, 0.4, col);
    T(s, b, x + 0.25, y + 0.85, 2.45, 1.2, { fontSize: 14 });
  });
}

// =====================================================================
// 3. Three levels
// =====================================================================
{
  const s = content("One case study, three levels of description", "The dataset links three levels. Gastronomic: what recipes do with rice. Agronomic and phenotypic: what the varieties named in recipes are like, such as grain shape and amylose. Genetic: where those varieties sit in rice diversity. None of these questions can be answered by one level alone; the value is in the links.");
  const lv = [
    ["Gastronomic", GOLD, "What recipes do with rice", "ingredients · quantities · steps · cuisine · region · course"],
    ["Agronomic and phenotypic", GREEN, "What the rice varieties are like", "grain size and shape · amylose · protein · stickiness · recommended use"],
    ["Genetic", PURPLE, "Where they sit in rice diversity", "genotyped or sequenced accessions · subpopulation"],
  ];
  lv.forEach(([h, col, q, d], i) => {
    const x = 0.6 + i * 4.1;
    card(s, x, 1.55, 3.7, 2.85);
    numCircle(s, i + 1, x + 0.25, 1.8, col);
    T(s, h, x + 0.8, 1.75, 2.75, 0.55, { fontFace: "Cambria", fontSize: 16, bold: true, color: DARK, valign: "middle" });
    T(s, q, x + 0.25, 2.5, 3.2, 0.6, { fontSize: 15, bold: true });
    T(s, d, x + 0.25, 3.2, 3.2, 1.0, { fontSize: 13, color: GREY });
    if (i < 2) line(s, x + 3.75, 2.95, x + 4.05, 2.95);
  });
  T(s, "Connected, they let us ask:", 0.6, 4.75, 12, 0.4, { fontSize: 15, bold: true });
  T(s, [
    { text: "“Which grain traits go with which recipes, sources and regions?”", options: { breakLine: true, paraSpaceAfter: 6 } },
    { text: "“How do Italian and Korean cuisines use rices that are genetically close?”" },
  ], 0.6, 5.2, 12, 1.0, { fontSize: 16, italic: true });
}

// =====================================================================
// 4. Why rice, why Italy and Korea
// =====================================================================
{
  const s = content("Why rice, why Italy and Korea", "Both Italian risotto rice and Korean short-grain rice are temperate japonica: genetically close rices used by two very different cuisines. That makes the pair a natural experiment. It also exposes a data contrast we will come back to: Italian recipes name the variety, Korean ones almost never do.");
  const col = (x, h, colr, items) => {
    card(s, x, 1.55, 4.6, 4.6);
    pill(s, h, x + 0.3, 1.8, 1.4, 0.42, colr);
    T(s, items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1, paraSpaceAfter: 10 } })), x + 0.3, 2.5, 4.0, 3.4, { fontSize: 16 });
  };
  col(0.6, "Italy", GOLD, ["Risotto, minestre, arancini, supplì, rice cakes", "Varieties named on the pack: Carnaroli, Vialone Nano, Arborio…", "Traditional collections tie each recipe to a region"]);
  col(8.13, "Korea", RED, ["Bap, bibimbap, deopbap, bokkeumbap, juk, gimbap", "Recipes say “short-grain” or “glutinous”, rarely a cultivar", "Techniques such as rice washing and the crust at the bottom of the pot"]);
  pill(s, "temperate japonica", 5.45, 3.35, 2.45, 0.6, GREEN, { fontSize: 15 });
  T(s, "Same rice group, two cuisines", 5.3, 4.05, 2.75, 0.4, { fontSize: 12, color: GREY, align: "center" });
}

// =====================================================================
// section helper
// =====================================================================
function section(n, title, sub, notes) {
  sec = title;
  const s = slideIn("SECTION");
  pill(s, n, 0.9, 3.1, 1.2, 0.75, GOLD, { fontSize: 22 });
  T(s, title, 2.45, 3.0, 9, 0.95, { fontFace: "Cambria", fontSize: 36, bold: true, color: WHITE, valign: "middle" });
  T(s, sub, 2.45, 4.1, 9.5, 0.5, { fontSize: 18, color: WHITE });
  s.addNotes(notes);
  return s;
}

// =====================================================================
// 5. Collect
// =====================================================================
section("01", "Collect", "From web pages to a corpus of 468 rice recipes", "Step one: collecting the recipes.");

// =====================================================================
// 6. Four sources
// =====================================================================
{
  const s = content("Four sources, two cuisines, 468 recipes", "Two Italian and two Korean sources. For GialloZafferano we kept only Italian recipes: 79 of its 328 rice recipes, such as sushi, paella or poke, were removed as not Italian. The two in each pair complement each other: a large popular site and a traditional collection. The imbalance is evident: 404 Italian recipes against 64 Korean ones. That is already a data fact that limits every comparison we make.");
  barH(s, "Rice recipes per source", ["GialloZafferano", "Accademia It. Cucina", "K-Food Archive", "My Korean Kitchen"], [249, 155, 24, 40],
    [HX.accent1, HX.accent1, HX.accent2, HX.accent2], 0.6, 1.5, 5.8, 4.9, { invertedColors: [HX.accent1, HX.accent1, HX.accent2, HX.accent2] });
  const src = [
    [GOLD, "GialloZafferano", "Names the variety; 79 non-Italian recipes removed"],
    [GOLD, "Accademia Italiana della Cucina", "Traditional regional recipes, each tied to a region"],
    [RED, "K-Food Archive", "Traditional dishes with their Korean names"],
    [RED, "My Korean Kitchen", "Widely used blog; quantities, times and nutrition"],
  ];
  src.forEach(([c, h, d], i) => {
    const y = 1.65 + i * 1.0;
    s.addShape(pres.shapes.OVAL, { x: 6.9, y: y + 0.06, w: 0.26, h: 0.26, fill: { color: c }, line: { type: "none" } });
    T(s, h, 7.35, y, 5.3, 0.4, { fontSize: 16, bold: true, color: DARK });
    T(s, d, 7.35, y + 0.4, 5.3, 0.4, { fontSize: 13, color: GREY });
  });
  T(s, "404 Italian (Italian text) · 64 Korean (English text)", 7.35, 5.85, 5.3, 0.4, { fontSize: 14, bold: true });
}

// =====================================================================
// 7. Every source carries its own bias
// =====================================================================
{
  const s = content("Every source carries its own bias", "Sources are not interchangeable. GialloZafferano names a rice cultivar in 209 of 249 recipes, the Accademia in 49 of 155, the Korean sources almost never: one Basmati in My Korean Kitchen. Each source also brings its own metadata: only the Accademia gives the region, only My Korean Kitchen gives nutrition, and only the Korean sources split the method into steps; the Italian sources give it as one block of text. Any question is therefore answered by one source more than the others. Knowing these biases is part of knowing the data.");
  s.addChart(pres.charts.BAR, [{ name: "% naming a cultivar", labels: ["GialloZafferano", "Accademia", "K-Food Archive", "My Korean Kitchen"], values: [84, 32, 0, 3] }], Object.assign({
    x: 0.6, y: 1.45, w: 5.4, h: 4.4, barDir: "col", showTitle: true, title: "Recipes that name a rice cultivar (%)", showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: '0"%"',
    chartColors: [HX.accent1, HX.accent1, HX.accent2, HX.accent2], invertedColors: [HX.accent1, HX.accent1, HX.accent2, HX.accent2], showLegend: false, valAxisHidden: true, valAxisMaxVal: 100,
    valGridLine: { style: "none" }, catGridLine: { style: "none" }, barGapWidthPct: 45,
  }, AX));
  const Y = "✓", N = "–";
  const hdr = (t) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: HX.dk2 }, align: "center" } });
  const row = (cells) => cells.map((c, i) => ({ text: c, options: { align: i ? "center" : "left", bold: i === 0 } }));
  s.addTable([
    [hdr("Source"), hdr("Region"), hdr("Course"), hdr("Nutrition"), hdr("Steps"), hdr("Korean title")],
    row(["GialloZafferano", N, N, N, "1 block", N]),
    row(["Accademia", Y, Y, N, "1 block", N]),
    row(["K-Food Archive", N, Y, N, "4 (median)", Y]),
    row(["My Korean Kitchen", N, Y, Y, "6 (median)", N]),
  ], { x: 6.5, y: 1.75, w: 6.23, colW: [1.75, 0.8, 0.8, 0.95, 1.05, 0.88], fontSize: 13, color: INK, border: { type: "solid", pt: 0.75, color: "D5DAD3" }, rowH: 0.72, valign: "middle", margin: 0.05 });
  T(s, "What each source provides", 6.5, 1.35, 6.2, 0.35, { fontSize: 12, color: GREY });
  T(s, [
    { text: "What we can ask depends on where the data comes from: ", options: { bold: true } },
    { text: "cultivar questions rest on GialloZafferano, regional ones on the Accademia, nutrition on My Korean Kitchen." },
  ], 0.6, 6.05, 12.1, 0.7, { fontSize: 15 });
}

// =====================================================================
// 8. Selection and access
// =====================================================================
{
  const s = content("Selection and access are data decisions too", "All four recipe sources were collected by web scraping, and the raw JSON files are the scraped pages, kept unmodified. Before any algorithm runs, we already made choices that shape the data: what counts as a rice recipe, which sites we can actually scrape, and how to keep the pipeline reproducible. GialloZafferano returns 328 rice recipes, but 79 of them are not Italian: sushi, paella, poke, curries and other fusion dishes. We classified them by hand, from title and ingredients, and removed them, leaving 249; they are kept in a separate file and can be added back with one flag. The Accademia search returns 170 recipes, but 15 of them are sauces, broths and sides with no rice, and are dropped. These are not technicalities; they are part of the result and must be documented.");
  const cols = [
    ["Selection rule", GOLD, "GialloZafferano: at least one rice-grain ingredient (328), then 79 non-Italian ones removed by hand: sushi, paella, poke, curries. Accademia: “riso” in the text, then 15 with no rice dropped."],
    ["Access", RED, "Maangchi was the first choice for Korean recipes but blocks automated access, so My Korean Kitchen replaced it."],
    ["Reproducibility", GREEN, "All recipe files are web-scraped: one scraper per source, raw JSON kept unmodified; one script rebuilds the whole knowledge graph, source fixes included."],
  ];
  cols.forEach(([h, c, b], i) => {
    const x = 0.6 + i * 4.1;
    card(s, x, 1.55, 3.75, 3.9);
    pill(s, h, x + 0.3, 1.85, 1.9, 0.42, c);
    T(s, b, x + 0.3, 2.55, 3.15, 2.8, { fontSize: 15 });
  });
  T(s, "Two different rules mean two different definitions of “a rice recipe”, and that difference stays in every count downstream.", 0.6, 5.8, 12.1, 0.5, { fontSize: 15, italic: true });
}

// =====================================================================
// 9. Harmonize
// =====================================================================
section("02", "Harmonize", "An ontology: one structure for four sources and two languages", "Step two, and in my view the most valuable one: harmonization, through an ontology.");

// =====================================================================
// 10. Why an ontology
// =====================================================================
{
  const s = content("Same rice, many names: why an ontology", "Without an ontology, “Riso Carnaroli” in one recipe and Carnaroli in a phenotype table are just two strings. The ontology turns names into identifiers, makes the precision of each mention explicit (a cultivar, a rice type, or just rice), and gives classes a meaning: rice flour is still rice, rice vinegar is not. Every class and property has Italian and English labels.");
  T(s, [
    { text: "Names become identifiers: ", options: { bold: true } }, { text: "“Riso Carnaroli” in a recipe and Carnaroli in a phenotype table point to one cultivar", options: { breakLine: true, paraSpaceAfter: 12 } },
    { text: "Precision is explicit: ", options: { bold: true } }, { text: "a rice mention is a named cultivar, a rice type, or just “rice”", options: { breakLine: true, paraSpaceAfter: 12 } },
    { text: "Classes carry meaning: ", options: { bold: true } }, { text: "rice flour is still rice; rice vinegar is not", options: { breakLine: true, paraSpaceAfter: 12 } },
    { text: "Two languages, one schema: ", options: { bold: true } }, { text: "Italian and English labels on every class and property" },
  ], 0.6, 1.6, 5.4, 4.3, { fontSize: 16 });
  // hierarchy
  const hx = 6.6, hw = 2.2;
  [["Food", DARK], ["Ingredient", GREEN], ["Rice", GOLD], ["RiceProduct", GOLD]].forEach(([n, c], i) => {
    node(s, n, hx, 1.5 + i * 0.95, hw, 0.5, c, { rectRadius: 0.25 });
    if (i) line(s, hx + hw / 2, 1.5 + i * 0.95, hx + hw / 2, 1.5 + (i - 1) * 0.95 + 0.5);
  });
  T(s, "subclass of ⊑", hx + hw / 2 + 0.15, 2.05, 1.6, 0.35, { fontSize: 11, color: GREY, valign: "middle" });
  // mappings
  card(s, 9.2, 1.5, 3.53, 3.35);
  T(s, "From text to class", 9.45, 1.65, 3.1, 0.35, { fontSize: 13, bold: true, color: DARK });
  const maps = [["“Riso Carnaroli”", "Variety Carnaroli"], ["“short-grain rice”", "RiceType"], ["“farina di riso”, leftover risotto", "RiceProduct"], ["“aceto di riso” (vinegar)", "Ingredient, not rice"]];
  maps.forEach(([a, b], i) => {
    T(s, [{ text: a, options: { breakLine: true } }, { text: "→ " + b, options: { bold: true, color: i === 3 ? RED : GREEN } }], 9.45, 2.1 + i * 0.68, 3.15, 0.62, { fontSize: 13 });
  });
  T(s, "OWL 2 in Turtle · labels in Italian and English", 0.6, 6.25, 6, 0.35, { fontSize: 12, color: GREY });
  T(s, "Rice, Variety and RiceType are linked by properties, not by subclassing: a recipe’s rice points to the cultivar it is made from.", 6.6, 5.3, 6.1, 0.8, { fontSize: 13, color: GREY });
}

// =====================================================================
// 11. Ontology at a glance (NEW)
// =====================================================================
{
  sec = "Harmonize";
  const s = content("The rice ontology at a glance", "Here is the whole schema on one slide. Three modules. On the left, recipes: each recipe belongs to a dataset, has a cuisine, possibly a region, a course and nutrition, ordered preparation steps, and ingredient usages that point to ingredients, with units. Rice is a kind of ingredient, and a rice product is a kind of rice. In the middle, the classification of rice: a named cultivar or a broad rice type. On the right, scientific records: genotypes, phenotypes and trait observations, each traceable to a study. The ontology reuses standard vocabularies, schema.org for recipes and steps, DCAT for datasets and QUDT for units, so it can be linked to other data.");
  const P = [[0.6, 6.15, "Recipes"], [6.95, 2.55, "Rice classification"], [9.7, 3.03, "Scientific records"]];
  P.forEach(([x, w, h]) => { card(s, x, 1.45, w, 4.8); T(s, h, x + 0.2, 1.55, w - 0.4, 0.35, { fontSize: 13, bold: true, color: GREY }); });
  const W = 1.75, H = 0.48;
  const ca = 0.8, cb = 2.8, cc = 4.8;
  const r1 = 2.1, r2 = 3.3, r3 = 4.5, r4 = 5.6;
  // recipes module
  node(s, "Dataset", ca, r1, W, H, GREY);
  node(s, "Cuisine · Region · Course · Nutrition", cb, r1, 3.75, H, GREY, { fontSize: 12 });
  node(s, "Recipe", ca, r2, W, H, DARK);
  node(s, "PreparationStep", ca, r3, W, H, GREY);
  node(s, "IngredientUsage", cb, r2, W, H, GREEN);
  node(s, "Unit", cb, r3, W, H, GREY);
  node(s, "Ingredient", cc, r2, W, H, GREEN);
  node(s, "Rice", cc, r3, W, H, GOLD);
  node(s, "RiceProduct", cc, r4, W, H, GOLD);
  line(s, ca + W / 2, r2, ca + W / 2, r1 + H);
  line(s, ca + W / 2, r2 + H, ca + W / 2, r3);
  line(s, ca + W - 0.2, r2, cb + 0.3, r1 + H);
  line(s, ca + W, r2 + H / 2, cb, r2 + H / 2);
  line(s, cb + W, r2 + H / 2, cc, r2 + H / 2);
  line(s, cb + W / 2, r2 + H, cb + W / 2, r3);
  line(s, cc + W / 2, r3, cc + W / 2, r2 + H, { color: HX.accent1 });
  line(s, cc + W / 2, r4, cc + W / 2, r3 + H, { color: HX.accent1 });
  edgeLabel(s, "⊑", cc + W / 2 + 0.05, r2 + H + 0.12, 0.3, { italic: false, fontSize: 12, color: GOLD, bold: true });
  edgeLabel(s, "⊑", cc + W / 2 + 0.05, r3 + H + 0.25, 0.3, { italic: false, fontSize: 12, color: GOLD, bold: true });
  edgeLabel(s, "hasUnit", cb + W / 2 + 0.05, r2 + H + 0.12, 0.8, { align: "left" });
  edgeLabel(s, "steps", ca + W / 2 + 0.05, r2 + H + 0.12, 0.8, { align: "left" });
  // classification
  const cx = 7.35, vW = 1.75;
  node(s, "Variety", cx, 3.3, vW, H, PURPLE);
  node(s, "RiceType", cx, 4.95, vW, H, PURPLE);
  line(s, cc + W, r3 + 0.15, cx, 3.3 + H / 2, { color: HX.accent4 });
  line(s, cc + W, r3 + 0.33, cx, 4.95 + H / 2, { color: HX.accent4 });
  edgeLabel(s, "cultivar (28)", cx, 3.82, vW, {});
  edgeLabel(s, "short-grain, glutinous", cx, 5.47, vW + 0.1, {});
  // scientific
  const sx = 9.95, sx2 = 11.25, sW = 1.2;
  node(s, "Genotype", sx, 2.1, 1.55, H, BLUE);
  node(s, "Phenotype", sx, 3.6, 1.55, H, BLUE);
  node(s, "Trait Observation", sx, 5.1, 1.55, H, BLUE, { fontSize: 12 });
  const stx = 11.7, stW = 0.95;
  node(s, "Study", stx, 3.6, stW, H, GREY);
  node(s, "Trait", stx, 5.1, stW, H, GREY);
  line(s, cx + vW, 3.3 + 0.1, sx, 2.1 + H / 2, { color: HX.accent6 });
  line(s, cx + vW, 3.3 + H / 2, sx, 3.6 + H / 2, { color: HX.accent6 });
  line(s, cx + vW, 4.95 + H / 2, sx, 3.6 + H - 0.05, { color: HX.accent6 });
  line(s, sx + 0.78, 5.1, sx + 0.78, 3.6 + H, { color: HX.accent6 });
  line(s, sx + 1.55, 5.1 + H / 2, stx, 5.1 + H / 2);
  line(s, sx + 1.55, 2.1 + H / 2, stx + stW / 2, 3.6);
  line(s, sx + 1.45, 5.1, stx, 3.6 + H - 0.05);
  edgeLabel(s, "fromStudy", stx - 0.1, 4.15, stW + 0.2, {});
  T(s, [
    { text: "Reuses standard vocabularies: ", options: { bold: true } },
    { text: "schema.org (Recipe, NutritionInformation, HowToStep) · DCAT (Dataset) · QUDT (Unit) · SKOS definitions · Dublin Core metadata" },
  ], 0.6, 6.38, 12.1, 0.5, { fontSize: 13 });
}

// =====================================================================
// 12. Reified usage + property chain (NEW)
// =====================================================================
{
  const s = content("Recipe and ingredient: a usage node and a shortcut", "How much rice does a recipe use? The quantity cannot sit on the rice itself, because the same Carnaroli is used by 176 recipes, each with its own amount. So every ingredient line becomes its own node, an ingredient usage, carrying quantity, unit, group and notes. That is precise but verbose to query. So the ontology also defines a direct link, hasIngredient, as a property chain: hasIngredientUsage followed by usesIngredient. A reasoner derives it; it is never stored twice. Other axioms fix the structure: each usage belongs to exactly one recipe and one ingredient, each step is identified by its recipe and number, and every recipe must have some rice.");
  const rx = 0.8, ry = 2.0, W = 2.9, H = 0.62;
  node(s, "Recipe\nRisotto alla milanese", rx, ry, W, H + 0.2, DARK, { fontSize: 13 });
  node(s, "Rice\nRiso Carnaroli", 5.0, ry, W - 0.4, H + 0.2, GOLD, { fontSize: 13 });
  node(s, "IngredientUsage", 2.9, 3.7, 2.4, H, GREEN);
  node(s, "Variety\nCarnaroli", 5.0, 5.15, W - 0.4, H + 0.2, PURPLE, { fontSize: 13 });
  line(s, rx + W, ry + 0.41, 5.0, ry + 0.41, { dash: "dash", color: HX.accent1, width: 1.75 });
  edgeLabel(s, "hasIngredient (derived)", rx + W, ry + 0.05, 5.0 - rx - W, { color: GOLD, bold: true });
  line(s, rx + 1.4, ry + H + 0.2, 3.3, 3.7);
  line(s, 4.9, 3.7, 5.7, ry + H + 0.2);
  edgeLabel(s, "hasIngredientUsage", 0.6, 3.15, 2.1, { align: "right" });
  edgeLabel(s, "usesIngredient", 5.4, 3.15, 1.4, { align: "left" });
  line(s, 6.9, ry + H + 0.2, 6.9, 5.15, { color: HX.accent4 });
  edgeLabel(s, "isDerivedFromVariety", 5.05, 4.3, 1.8, { align: "right" });
  card(s, 2.6, 4.55, 2.4, 1.2, TINT);
  T(s, [
    { text: "hasQuantity  320", options: { breakLine: true } },
    { text: "hasUnit  gram", options: { breakLine: true } },
    { text: "(or the raw text, e.g. “q.b.”)", options: { color: GREY } },
  ], 2.75, 4.62, 2.2, 1.1, { fontSize: 12 });
  line(s, 4.1, 4.32, 4.1, 4.55, { arrow: false, color: HX.accent3 });
  // axioms
  card(s, 7.95, 1.45, 4.78, 5.0);
  T(s, "Axioms", 8.2, 1.58, 4, 0.35, { fontSize: 14, bold: true, color: DARK });
  const ax = [
    ["hasIngredientUsage ∘ usesIngredient ⊑ hasIngredient", "property chain: the shortcut is inferred, not stored"],
    ["Recipe ⊑ ∃ hasIngredient . Rice", "every recipe has some rice"],
    ["IngredientUsage: 1 recipe, 1 ingredient", "exact qualified cardinality"],
    ["PreparationStep key: (recipe, step number)", "owl:hasKey"],
    ["Inverse pairs (hasX / isXOf)", "one direction stored, the reasoner adds the other"],
  ];
  ax.forEach(([a, b], i) => {
    T(s, [{ text: a, options: { bold: true, breakLine: true } }, { text: b, options: { color: GREY, fontSize: 12 } }], 8.2, 2.05 + i * 0.86, 4.4, 0.82, { fontSize: 13 });
  });
  T(s, "Quantities belong to one recipe’s use of an ingredient, not to the ingredient.", 0.6, 6.45, 7.4, 0.4, { fontSize: 14, italic: true });
}

// =====================================================================
// 13. Cultivars, types, traits (NEW)
// =====================================================================
{
  const s = content("Rice, traits and studies: every value keeps its source", "On the scientific side, a measurement is never attached directly to a cultivar. Each value is a trait observation, linked to the cultivar's phenotype, to the trait, to a unit and to the study it comes from. This is what lets Baldo have two amylose values, 17.7 percent from the Ente Nazionale Risi and 14.4 percent from Zhao et al. 2011, side by side, instead of one unsourced average. Rice types, used for the Korean recipes, carry population summaries: sample size, median, minimum and maximum, and the accessions they were computed on.");
  const H = 0.55;
  node(s, "Variety\nBaldo", 0.8, 1.6, 2.0, H + 0.25, PURPLE, { fontSize: 13 });
  node(s, "Phenotype", 0.8, 3.0, 2.0, H, BLUE);
  line(s, 1.8, 2.4, 1.8, 3.0, { color: HX.accent6 });
  const obs = (y, v, st) => {
    card(s, 3.55, y, 3.9, 0.95, TINT);
    T(s, [{ text: "TraitObservation", options: { bold: true, color: BLUE, breakLine: true } }, { text: "AmyloseContent = " + v, options: { bold: true, breakLine: true } }, { text: "fromStudy: " + st, options: { color: GREY } }], 3.7, y + 0.06, 3.7, 0.85, { fontSize: 12 });
  };
  obs(1.6, "17.7 %", "Ente Nazionale Risi");
  obs(2.75, "14.36 %", "Zhao et al. 2011");
  line(s, 3.55, 2.07, 2.8, 3.15, { color: HX.accent6 });
  line(s, 3.55, 3.22, 2.8, 3.3, { color: HX.accent6 });
  node(s, "RiceType\nshort-grain rice", 0.8, 5.35, 2.0, H + 0.25, PURPLE, { fontSize: 13 });
  card(s, 3.55, 5.2, 3.9, 1.1, TINT);
  T(s, [{ text: "Aggregate TraitObservation", options: { bold: true, color: BLUE, breakLine: true } }, { text: "AmyloseContent: n = 7, median 17.1 %", options: { bold: true, breakLine: true } }, { text: "min 13.2 · max 18.4 · Korean accessions, Zhao 2011", options: { color: GREY } }], 3.7, 5.26, 3.7, 1.0, { fontSize: 12 });
  line(s, 2.8, 5.75, 3.55, 5.75, { color: HX.accent6 });
  // right column
  const pts = [
    ["Cultivar or rice type", "a named cultivar (28) or a grain category (2); disjoint classes, both can carry a phenotype"],
    ["One observation, one value, one study", "sources sit side by side and are never averaged"],
    ["Population summaries", "for rice types: n, median, min, max and the sampled accessions"],
    ["Genotypes as links", "accession ID, subpopulation, SRA run; the variants stay in the source database"],
    ["26 traits in their own vocabulary", "amylose, stickiness, grain size, colour… (rice-traits.ttl)"],
  ];
  pts.forEach(([a, b], i) => {
    s.addShape(pres.shapes.OVAL, { x: 7.95, y: 1.68 + i * 0.95, w: 0.2, h: 0.2, fill: { color: i % 2 ? BLUE : PURPLE }, line: { type: "none" } });
    T(s, [{ text: a, options: { bold: true, breakLine: true } }, { text: b, options: { color: GREY, fontSize: 13 } }], 8.35, 1.6 + i * 0.95, 4.4, 0.9, { fontSize: 14 });
  });
}

// =====================================================================
// 14. Axioms make the scope explicit (NEW)
// =====================================================================
{
  const s = content("An axiom forced us to check the data", "In version 0.4.2 we made the scope explicit in the schema: every recipe has some rice. But under the open-world assumption this axiom does not reject a recipe without rice: a reasoner would simply assume an unnamed rice exists. So the data itself must satisfy the axiom, and when we checked, 22 of 483 recipes had no rice. 15 were sauces, broths and side dishes that the Accademia lists among its rice recipes: we excluded them. One, Risotto alla gallurese, omits rice from its ingredient list although the method cooks it: we fixed it in the build script, leaving the source untouched. Six used rice only as flour, starch or leftover risotto: we introduced the class rice product, a subclass of rice. Rice vinegar or rice wine do not make a rice recipe and stay plain ingredients.");
  card(s, 0.6, 1.55, 5.6, 4.7);
  T(s, "Recipe ⊑ ∃ hasIngredient . Rice", 0.9, 1.85, 5.1, 0.6, { fontFace: "Cambria", fontSize: 22, bold: true, color: DARK });
  T(s, "“Every recipe in the dataset has some rice.”", 0.9, 2.5, 5.1, 0.4, { fontSize: 15, italic: true });
  T(s, [
    { text: "Under the open-world assumption the axiom rejects nothing: a reasoner would just assume an unnamed rice exists.", options: { breakLine: true, paraSpaceAfter: 10 } },
    { text: "So the data must satisfy it. We checked: ", options: {} },
    { text: "22 of 483 recipes had no rice.", options: { bold: true } },
  ], 0.9, 3.15, 5.1, 2.8, { fontSize: 15 });
  const st = [
    ["15", RED, "excluded", "sauces, broths and sides listed among the Accademia’s rice recipes"],
    ["1", GOLD, "fixed", "Risotto alla gallurese: rice missing from the ingredient list, fixed in the build, source untouched"],
    ["6", GREEN, "rescued", "rice flour, rice starch, leftover risotto: new class RiceProduct ⊑ Rice"],
  ];
  st.forEach(([n, c, h, d], i) => {
    const y = 1.6 + i * 1.5;
    T(s, n, 6.7, y, 1.2, 1.0, { fontFace: "Cambria", fontSize: 48, bold: true, color: c, valign: "middle" });
    T(s, [{ text: h, options: { bold: true, breakLine: true, fontSize: 16, color: DARK } }, { text: d }], 8.0, y + 0.05, 4.7, 1.1, { fontSize: 14 });
  });
  T(s, "Rice vinegar, rice wine and rice milk stay plain ingredients: seasoning with rice does not make a rice recipe.", 0.6, 6.45, 12.1, 0.4, { fontSize: 14, italic: true });
}

// =====================================================================
// 15. Knowledge graph in numbers (updated)
// =====================================================================
{
  const s = content("The knowledge graph in numbers", "Some numbers. 468 recipes, 4,881 ingredient lines over 1,088 distinct ingredients, 28 cultivars with 203 trait observations from 17 studies, about 44 thousand triples in total. Crucially, the graph is not written by hand: one script regenerates it from the raw files, and the schema, the trait vocabulary and the data live in separate files, so the schema can be versioned and inspected on its own. It went through eight versions, from 0.1 to 0.4.2.");
  const st = [
    ["468", GOLD, "recipes: 404 Italian and 64 Korean, from 4 sources"],
    ["4,881", GREEN, "ingredient lines over 1,088 ingredients, with quantity, unit or raw text"],
    ["203", GOLD, "trait observations on 26 traits, from 17 studies, for 28 cultivars and 2 rice types"],
    ["~44k", GREEN, "RDF triples: 722 schema, 105 trait vocabulary, 43,471 data"],
  ];
  st.forEach(([n, c, d], i) => {
    const x = 0.6 + (i % 2) * 6.2, y = 1.6 + Math.floor(i / 2) * 1.55;
    T(s, n, x, y, 2.6, 1.1, { fontFace: "Cambria", fontSize: 48, bold: true, color: c, valign: "middle" });
    T(s, d, x + 2.75, y + 0.1, 3.1, 0.95, { fontSize: 15, valign: "middle" });
  });
  card(s, 0.6, 4.95, 12.13, 1.4);
  T(s, [
    { text: "Generated, not hand-made: ", options: { bold: true } },
    { text: "one script rebuilds the data graph from the raw JSON and CSV files. Schema (TBox), trait vocabulary and data (ABox) live in separate files, so the schema is versioned on its own: 0.1 → 0.4.2." },
  ], 0.9, 5.12, 11.6, 1.1, { fontSize: 15, valign: "middle" });
}

// =====================================================================
// 16. Using the graph (NEW)
// =====================================================================
{
  const s = content("Using the graph: reason, query, ask", "Three ways to use the graph. First, reasoning: an OWL 2 RL rule engine materializes what the axioms imply, such as the inverse links, the direct hasIngredient shortcut and all superclasses, growing the graph from 44 to 101 thousand triples. It is rule-based, so it does not handle existential restrictions and is not a full consistency check. Second, SPARQL queries, on the plain or the inferred graph: for example, the 176 recipes that use Carnaroli, or the amylose and stickiness of each cultivar with its source. Third, a language model whose only tool runs SPARQL: it must answer from query results, cite the sources and show the query. And a lesson: the reasoner itself had a bug with owl:hasKey that merged all the steps of a recipe; we caught it because the numbers stopped making sense.");
  const cs = [
    ["1", "Reason", GOLD, "OWL 2 RL closure (owlrl)", "44,298 → 101,418 triples: inverse links, the hasIngredient shortcut, all superclasses. Rule-based: no existentials, no full consistency check."],
    ["2", "Query", GREEN, "SPARQL, plain or inferred graph", "“176 recipes use Carnaroli”; amylose and stickiness of every cultivar, with unit and study."],
    ["3", "Ask", PURPLE, "An LLM with one tool: run_sparql", "Answers only from query results, cites recipes and studies, states the limits of the data and shows the query."],
  ];
  cs.forEach(([n, h, c, sub, d], i) => {
    const x = 0.6 + i * 4.1;
    card(s, x, 1.55, 3.75, 3.85);
    numCircle(s, n, x + 0.3, 1.85, c, 0.5);
    T(s, h, x + 1.0, 1.85, 2.5, 0.5, { fontFace: "Cambria", fontSize: 20, bold: true, color: DARK, valign: "middle" });
    T(s, sub, x + 0.3, 2.6, 3.2, 0.5, { fontSize: 14, bold: true });
    T(s, d, x + 0.3, 3.15, 3.2, 2.1, { fontSize: 14 });
  });
  T(s, [
    { text: "Tools are data too: ", options: { bold: true } },
    { text: "owlrl applies owl:hasKey wrongly and merged all the steps of each recipe (one recipe ended up with 28 serving counts). The key is set aside during the closure, and a check confirms no false merges." },
  ], 0.6, 5.7, 12.1, 0.9, { fontSize: 14 });
}

// =====================================================================
// 17. What is harmonized, what is not yet (rewritten)
// =====================================================================
{
  const s = content("What is harmonized, and what is not yet", "Being honest about the state of harmonization. Rice is fully harmonized: every rice mention points to a cultivar, a rice type or generic rice, and cultivars carry their phenotypes and genotypes. Units, cuisines, regions and courses are controlled. But other ingredients are still matched by name within each source: of 1,106 ingredient entities used, only 4 appear in both cuisines: rice, Basmati rice, broccoli and zucchini. Italian and Korean recipes share a structure but not yet a vocabulary of ingredients. That is the next step.");
  card(s, 0.6, 1.55, 3.6, 4.3);
  pill(s, "Harmonized", 0.85, 1.8, 1.6, 0.42, GREEN);
  T(s, [
    { text: "Rice: 28 cultivars, 2 rice types, generic rice, rice products", options: { bullet: true, breakLine: true, paraSpaceAfter: 6 } },
    { text: "44 units", options: { bullet: true, breakLine: true, paraSpaceAfter: 6 } },
    { text: "Cuisines, 18 regions, courses", options: { bullet: true, breakLine: true, paraSpaceAfter: 6 } },
    { text: "One schema for all sources", options: { bullet: true } },
  ], 0.85, 2.45, 3.15, 3.2, { fontSize: 14 });
  card(s, 4.45, 1.55, 3.6, 4.3);
  pill(s, "Not yet", 4.7, 1.8, 1.3, 0.42, RED);
  T(s, [
    { text: "Other ingredients are matched by name, within each source", options: { bullet: true, breakLine: true, paraSpaceAfter: 6 } },
    { text: "No dish types or techniques yet: the method is free text", options: { bullet: true, breakLine: true, paraSpaceAfter: 6 } },
    { text: "Italian and Korean share a structure, not a vocabulary", options: { bullet: true } },
  ], 4.7, 2.45, 3.15, 3.2, { fontSize: 14 });
  s.addChart(pres.charts.DOUGHNUT, [{ name: "Ingredients", labels: ["Only Italian", "Shared", "Only Korean"], values: [868, 4, 234] }], Object.assign({
    x: 8.4, y: 1.45, w: 4.33, h: 4.5, holeSize: 55, showTitle: true, title: "Ingredient entities used (1,106)", showValue: true, showPercent: false, showLegend: true, legendPos: "b",
    chartColors: [HX.accent1, HX.accent3, HX.accent2], dataLabelColor: "FFFFFF", dataLabelFontSize: 11,
  }, AX, { dataLabelColor: "FFFFFF" }));
  T(s, "Only 4 ingredients appear in both cuisines: rice, Basmati, broccoli, zucchini.", 8.4, 6.05, 4.33, 0.6, { fontSize: 12, color: GREY });
}

// =====================================================================
// 18. What the corpus already tells us
// =====================================================================
{
  const s = content("What the corpus already tells us", "Even simple counts are informative once rice is harmonized. Carnaroli dominates the Italian recipes with 176, followed by Vialone Nano with 35 and Arborio with 25. Across all 468 recipes, 259 name a cultivar, 21 a rice type, 182 just say rice, and 6 use rice only as a product, such as flour or leftover risotto. Keep Carnaroli and Vialone Nano in mind: they will come back.");
  barH(s, "Italian recipes naming each rice cultivar", ["Carnaroli", "Vialone Nano", "Arborio", "Venere (black)", "Basmati", "Roma", "Ribe", "Sant’Andrea", "Balilla"], [176, 35, 25, 8, 5, 3, 2, 2, 2], [HX.accent1], 0.6, 1.45, 6.4, 5.2);
  const st = [["259", DARK, "recipes name a cultivar"], ["21", GREEN, "name a rice type (short-grain, glutinous)"], ["182", GREEN, "say only “rice”"], ["6", GREEN, "use rice only as a product (flour, leftover risotto)"]];
  st.forEach(([n, c, d], i) => {
    const y = 1.65 + i * 1.15;
    pill(s, n, 7.5, y, 1.3, 0.62, c, { fontSize: 20 });
    T(s, d, 9.05, y, 3.7, 0.62, { fontSize: 15, valign: "middle" });
  });
  T(s, "All 468 recipes, by the most specific rice they name", 7.5, 6.3, 5.2, 0.35, { fontSize: 12, color: GREY });
}

// =====================================================================
// 19. Enrich
// =====================================================================
section("03", "Enrich", "Linking recipes to the phenotype and genotype of the rice", "Step three: connecting the gastronomic level to agronomy and genetics.");

// =====================================================================
// 20. Linking cultivars to phenotype and genotype
// =====================================================================
{
  const s = content("Linking cultivars to phenotype and genotype", "Each cultivar in the ontology is linked to phenotype and genotype records. Note what a genotype means here: a link to a genotyped or sequenced accession, with ID and subpopulation, not the millions of variants themselves, which stay in the source database. Coverage is partial: 24 of 28 cultivars have a phenotype, 14 a genotype, and 62 percent of the Italian recipes, 250 of 404, reach both.");
  const hdr = (t) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: HX.dk2 } } });
  s.addTable([
    [hdr("Data"), hdr("Source"), hdr("Cultivars")],
    ["Phenotype", "Ente Nazionale Risi: milled-rice grain size, amylose, stickiness, recommended use", { text: "23", options: { align: "right" } }],
    ["Phenotype", "Zhao et al. 2011 / Xie et al. 2015 via RiceVarMap", { text: "3", options: { align: "right" } }],
    ["Genotype", "RiceVarMap v3: SNP/INDEL genotypes of 4,726 accessions", { text: "10", options: { align: "right" } }],
    ["Genotype", "Zhao et al. 2011, 44K SNP array", { text: "2", options: { align: "right" } }],
    ["Genotype", "NCBI SRA: whole-genome raw reads, not yet variant-called", { text: "2", options: { align: "right" } }],
  ], { x: 0.6, y: 1.55, w: 7.3, colW: [1.35, 4.85, 1.1], fontSize: 13, color: INK, border: { type: "solid", pt: 0.75, color: "D5DAD3" }, valign: "middle", margin: 0.06, rowH: 0.62 });
  const st = [["24 / 28", "cultivars with a phenotype"], ["14 / 28", "cultivars with a genotype"], ["62%", "of Italian recipes (250 / 404) reach both"]];
  st.forEach(([n, d], i) => {
    T(s, n, 8.5, 1.5 + i * 1.6, 4.2, 0.8, { fontFace: "Cambria", fontSize: 40, bold: true, color: i === 2 ? GOLD : GREEN });
    T(s, d, 8.5, 2.3 + i * 1.6, 4.2, 0.45, { fontSize: 14, color: GREY });
  });
}

// =====================================================================
// 21. Amylose and stickiness
// =====================================================================
{
  const s = content("Amylose and stickiness separate kitchen uses", "This is where the levels start to talk to each other. Two phenotypes measured on milled rice, amylose and stickiness, already separate the recommended kitchen uses: waxy rices with almost no amylose for sweets, high-amylose long grains for salads and sides, risotto and soup rices in between. With the recipes linked, we can test this against what cooks actually do. Caveat: Carnaroli and Vialone Nano have amylose around 24 percent but no stickiness value, so they are not on this chart.");
  const xs = [0.7, 0.5, 17.7, 17.8, 18, 16.8, 16.4, 19.1, 17.4, 18.8, 25.6, 24.7, 25, 23.5];
  const sw = [13, 10.3, null, null, null, null, null, null, null, null, null, null, null, null];
  const ri = [null, null, 4.9, 7.2, 5.2, 5.1, 4.3, null, null, null, null, null, null, null];
  const so = [null, null, null, null, null, null, null, 6, 5, 4.7, null, null, null, null];
  const sa = [null, null, null, null, null, null, null, null, null, null, 1.7, 1.8, 1.4, 3.1];
  s.addChart(pres.charts.SCATTER, [
    { name: "X", values: xs }, { name: "Sweets (waxy)", values: sw }, { name: "Risotto", values: ri }, { name: "Soups, sweets, sushi", values: so }, { name: "Salads and sides", values: sa },
  ], Object.assign({
    x: 0.6, y: 1.45, w: 7.4, h: 5.3, lineSize: 0, lineDataSymbolSize: 10, showTitle: true, title: "Italian cultivars, milled rice (Ente Nazionale Risi)",
    chartColors: [HX.accent4, HX.accent1, HX.accent3, HX.accent2], showLegend: true, legendPos: "b",
    showValAxisTitle: true, valAxisTitle: "Stickiness (g·cm)", showCatAxisTitle: true, catAxisTitle: "Amylose (%)", valAxisTitleFontSize: 10, catAxisTitleFontSize: 10,
    valAxisTitleColor: HX.dk1, catAxisTitleColor: HX.dk1, valGridLine: { color: "D5DAD3", size: 0.5 }, catGridLine: { style: "none" },
  }, AX));
  T(s, [
    { text: "Waxy rice: ", options: { bold: true } }, { text: "almost no amylose, very sticky, used for sweets", options: { breakLine: true, paraSpaceAfter: 10 } },
    { text: "Long grains: ", options: { bold: true } }, { text: "high amylose, firm and separate, used for salads and sides", options: { breakLine: true, paraSpaceAfter: 10 } },
    { text: "Risotto and soup rices ", options: { bold: true } }, { text: "sit in between" },
  ], 8.5, 1.6, 4.2, 3.0, { fontSize: 15 });
  T(s, "Use groups from the recommended use in the Ente Nazionale Risi sheet; 14 cultivars with both values and a single use group.", 8.5, 5.6, 4.2, 0.9, { fontSize: 12, color: GREY });
}

// =====================================================================
// 22. Most cooked, least characterized
// =====================================================================
{
  const s = content("The most cooked rices are the least characterized", "A recurring pattern in data work: what matters most to the domain is not what is best covered by the databases. Carnaroli and Vialone Nano, the stars of Italian risotto, with 176 and 35 recipes, have no ready-made genotype in the big rice diversity panels. For them only raw sequencing reads exist, so we have to align and call variants ourselves before they can be compared with the other cultivars.");
  [["176", "Carnaroli"], ["35", "Vialone Nano"]].forEach(([n, l], i) => {
    const x = 0.6 + i * 2.75;
    card(s, x, 1.55, 2.5, 2.45);
    T(s, n, x + 0.3, 1.7, 2.0, 0.95, { fontFace: "Cambria", fontSize: 48, bold: true, color: GOLD });
    T(s, "recipes", x + 0.3, 2.65, 2.0, 0.35, { fontSize: 13, color: GREY });
    pill(s, l, x + 0.3, 3.25, 1.9, 0.45, DARK, { fontSize: 13 });
  });
  T(s, "The two varieties most often named in the recipes are not in RiceVarMap, Zhao 2011 or the 3,000 Rice Genomes Project.", 0.6, 4.35, 5.3, 0.9, { fontSize: 15, bold: true });
  T(s, "Only whole-genome raw reads are public, in NCBI SRA.", 0.6, 5.35, 5.3, 0.5, { fontSize: 15 });
  const steps = [["Raw reads (NCBI SRA)", GREEN], ["Align to reference genome", GREY], ["Call variants", GREY], ["Comparable genotype", GOLD]];
  steps.forEach(([t, c], i) => {
    pill(s, t, 7.6, 1.6 + i * 1.15, 4.4, 0.6, c, { fontSize: 14 });
    if (i) line(s, 9.8, 1.6 + (i - 1) * 1.15 + 0.6, 9.8, 1.6 + i * 1.15);
  });
  T(s, "Work still to do", 7.6, 6.15, 4.4, 0.35, { fontSize: 12, color: GREY, align: "center" });
}

// =====================================================================
// 23. Korean recipes
// =====================================================================
{
  const s = content("Korean recipes don’t name cultivars", "The Korean side shows a different data gap. 41 of 64 recipes just say rice. When the grain type is given, short-grain or glutinous, the recipe links to a rice type that carries an aggregate phenotype computed over Korean accessions: median amylose 17 percent for short-grain rice, practically zero for glutinous rice. It is a coarser link, and the model says so explicitly. 21 of the 64 Korean recipes reach a phenotype this way. An open question is whether a generic rice in a Korean recipe should count as short-grain.");
  barH(s, "How the 64 Korean recipes name their rice", ["Only “rice”", "Rice type", "Basmati", "Rice flour only"], [41, 21, 1, 1], [HX.accent2], 0.6, 1.45, 5.6, 4.6);
  T(s, "Rice type: short-grain or glutinous. Most specific mention per recipe.", 0.6, 6.15, 5.6, 0.4, { fontSize: 12, color: GREY });
  T(s, "Fallback: a phenotype of the rice type, not of a cultivar", 6.7, 1.55, 6.0, 0.5, { fontSize: 16, bold: true });
  T(s, "Median, min and max over the Korean accessions of Zhao et al. 2011", 6.7, 2.05, 6.0, 0.4, { fontSize: 13, color: GREY });
  T(s, "17.1%", 6.7, 2.65, 2.4, 0.9, { fontFace: "Cambria", fontSize: 40, bold: true, color: GREEN, valign: "middle" });
  T(s, "amylose, short-grain rice (13.2–18.4, n = 7)", 9.0, 2.65, 3.73, 0.9, { fontSize: 14, valign: "middle" });
  T(s, "0.09%", 6.7, 3.8, 2.4, 0.9, { fontFace: "Cambria", fontSize: 40, bold: true, color: PURPLE, valign: "middle" });
  T(s, "amylose, glutinous rice (n = 2)", 9.0, 3.8, 3.73, 0.9, { fontSize: 14, valign: "middle" });
  T(s, "Only 21 of 64 Korean recipes reach a phenotype this way.", 6.7, 5.1, 6.0, 0.5, { fontSize: 15, bold: true });
}

// =====================================================================
// 24. Questions
// =====================================================================
{
  const s = content("Questions we can now ask about rice", "Here is the point of all the work: the questions the dataset lets us ask. With the recipes alone we can already compare sources, study regional pairings and portion sizes. Linking grain traits opens questions on which rice suits which recipe, whether cooks follow the recommended uses, and substitution. Genetics and the Italy–Korea comparison are only partly answerable today: they need the genotypes of Carnaroli and Vialone Nano, Korean cultivars, and ingredients harmonized across the two languages.");
  const q = [
    ["Recipes alone", "Now", GREEN, ["Which rice do popular and traditional sources cook with?", "Which ingredients go with rice in each Italian region?", "How much rice per serving, by cuisine and source?"]],
    ["Recipes × grain traits", "Now, Italy", GREEN, ["Which grain traits go with which recipes and sources?", "Do cooks follow the recommended use of each variety?", "Which cultivar can replace another, judging by its phenotype?"]],
    ["Recipes × genetics", "Partly", GOLD, ["Are genetically close cultivars used in the same recipes?", "Which genetic differences lie behind the cooking differences of risotto rices?"]],
    ["Italy × Korea", "Partly", GOLD, ["How do two cuisines use genetically close temperate japonica rices?", "Which ingredients go with rice in both, once names are aligned?"]],
  ];
  q.forEach(([h, tag, c, items], i) => {
    const x = 0.6 + (i % 2) * 6.2, y = 1.5 + Math.floor(i / 2) * 2.6;
    card(s, x, y, 5.93, 2.35);
    T(s, h, x + 0.3, y + 0.2, 3.8, 0.45, { fontFace: "Cambria", fontSize: 17, bold: true, color: DARK, valign: "middle" });
    pill(s, tag, x + 4.35, y + 0.22, 1.3, 0.4, c);
    T(s, items.map((t, k) => ({ text: t, options: { bullet: true, breakLine: k < items.length - 1, paraSpaceAfter: 4 } })), x + 0.3, y + 0.8, 5.35, 1.5, { fontSize: 14 });
  });
}

// =====================================================================
// 25. A first answer
// =====================================================================
{
  const s = content("A first answer: which rice does each source cook with?", "A first, simple answer from the data, one SPARQL query away. Counting which cultivar each Italian recipe names, by source: GialloZafferano, the popular site, converges on Carnaroli, 156 of 209 mentions. The Accademia, the traditional collection, splits between Carnaroli and Vialone Nano, 20 and 16 of 49, and 13 of those 16 Vialone Nano recipes come from Veneto, where that rice is grown. Same cuisine, different rice. Is that the grain, regional tradition, or simply what the authors buy? The phenotypes are linked, so we can start asking; but with one dominant source, the answer is only as good as the data behind it, which is the point of this talk.");
  s.addChart(pres.charts.BAR, [
    { name: "Carnaroli", labels: ["GialloZafferano (209)", "Accademia (49)"], values: [156, 20] },
    { name: "Vialone Nano", labels: ["GialloZafferano (209)", "Accademia (49)"], values: [19, 16] },
    { name: "Arborio", labels: ["GialloZafferano (209)", "Accademia (49)"], values: [15, 10] },
    { name: "Other", labels: ["GialloZafferano (209)", "Accademia (49)"], values: [19, 3] },
  ], Object.assign({
    x: 0.6, y: 1.45, w: 7.2, h: 4.4, barDir: "bar", barGrouping: "percentStacked", showTitle: true, title: "Share of cultivar mentions, Italian recipes",
    chartColors: [HX.accent1, HX.accent3, HX.accent6, HX.accent4], showLegend: true, legendPos: "b", showValue: true, dataLabelPosition: "ctr", dataLabelColor: "FFFFFF",
    valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" }, catAxisOrientation: "maxMin", barGapWidthPct: 40,
  }, AX, { dataLabelColor: "FFFFFF" }));
  pill(s, "GialloZafferano → Carnaroli", 8.3, 1.6, 4.43, 0.45, GOLD, { fontSize: 14 });
  T(s, "156 of 209 cultivar mentions", 8.4, 2.1, 4.3, 0.35, { fontSize: 13, color: GREY });
  pill(s, "Accademia → Carnaroli and Vialone Nano", 8.3, 2.65, 4.43, 0.45, GREEN, { fontSize: 14 });
  T(s, "20 and 16 of 49; 13 of the 16 Vialone Nano recipes are from Veneto", 8.4, 3.15, 4.3, 0.6, { fontSize: 13, color: GREY });
  card(s, 8.3, 4.0, 4.43, 1.85);
  T(s, [
    { text: "Same cuisine, different rice. ", options: { bold: true } },
    { text: "Grain, regional tradition or market? The phenotypes are linked, so we can start asking; but 81% of the mentions come from one source." },
  ], 8.5, 4.12, 4.05, 1.65, { fontSize: 14 });
  T(s, "Other: Venere, Basmati, Roma, Ribe, Sant’Andrea, Balilla", 0.6, 6.0, 7.2, 0.35, { fontSize: 12, color: GREY });
}

// =====================================================================
// 26. Data quality
// =====================================================================
{
  sec = "Conclusions";
  const s = slideIn("CONTENT");
  s.addText("Data quality needs care and provenance", { placeholder: "title" });
  s.addNotes("Four lessons on quality. Sources disagree, so we keep every value with its source rather than averaging. The population a trait was measured on matters: a trait measured on Chinese hybrids tells us nothing about Carnaroli. Quantities are messy: almost a quarter of the ingredient lines have no number. And scope is a decision: which recipes count as rice recipes changes every number in this talk, so every choice is documented with its reason.");
  const q = [
    ["Sources disagree", RED, "Baldo amylose: 17.7% (Ente Risi) vs 14.4% (Zhao 2011). Different accession, method, place and year."],
    ["Populations matter", GOLD, "Chalkiness and gel consistency in RiceVarMap come only from Chinese hybrid rice: they say nothing about risotto rice."],
    ["Quantities are messy", PURPLE, "1,122 of 4,881 ingredient lines (23%) have no numeric quantity: “q.b.”, “a pinch”, or nothing at all."],
    ["Scope is a decision", GREEN, "Dropping 15 non-rice recipes and counting rice flour as rice changes every count; each choice is documented with its reason."],
  ];
  q.forEach(([h, c, b], i) => {
    const x = 0.6 + (i % 2) * 6.2, y = 1.5 + Math.floor(i / 2) * 2.5;
    card(s, x, y, 5.93, 2.2);
    pill(s, h, x + 0.3, y + 0.25, 2.5, 0.42, c);
    T(s, b, x + 0.3, y + 0.9, 5.3, 1.2, { fontSize: 15 });
  });
}

// =====================================================================
// 26b. What we can publish (licensing)
// =====================================================================
{
  const s = content("What we can publish: the ontology yes, the data no", "What can we make public? The ontology, yes: the schema and the trait vocabulary are our own work, and we publish them under CC BY 4.0. The knowledge graph, no: all its recipe files were obtained by web scraping of third-party sites. The method texts, descriptions and images are the authors' expression, and the recipe collections are protected as databases, with terms of use that forbid reproduction. The text and data mining exception for research organisations lets Sapienza collect and analyse them, not redistribute them. So the data stays at Sapienza. What we can share is the code, so that other researchers can rebuild the graph themselves, and our results: counts, statistics and analyses like the ones in this talk. But we cannot grant others the right to download: each user needs their own legal basis, for example being a research organisation in the EU. This is not legal advice: the university's legal office should confirm before release.");
  const rows = [
    ["Ontology (TBox) and trait vocabulary", "our own work: 22 classes, 93 properties, 26 traits", "Publish \u00B7 CC BY 4.0", GREEN],
    ["Knowledge graph (ABox)", "recipes web-scraped from four third-party sites: ingredient lists, 810 method texts, descriptions, image links", "Not published", RED],
    ["Code to rebuild it", "scrapers and build script; each user needs their own right to download", "Publish \u00B7 research use", GOLD],
    ["Results", "counts, statistics and analyses, as in this talk", "Publish", GREEN],
  ];
  rows.forEach(([h, d, tag, c], i) => {
    const y = 1.5 + i * 1.15;
    card(s, 0.6, y, 7.6, 1.0);
    T(s, [{ text: h, options: { bold: true, breakLine: true, color: DARK } }, { text: d, options: { fontSize: 12, color: GREY } }], 0.85, y + 0.1, 4.2, 0.85, { fontSize: 15, valign: "middle" });
    pill(s, tag, 5.25, y + 0.28, 2.75, 0.45, c, { fontSize: 12 });
  });
  card(s, 8.5, 1.5, 4.23, 4.45);
  T(s, "Why (EU and Italian law)", 8.75, 1.65, 3.8, 0.4, { fontSize: 15, bold: true, color: DARK });
  T(s, [
    { text: "All recipe JSON files come from web scraping of third-party sites", options: { bullet: true, breakLine: true, paraSpaceAfter: 6 } },
    { text: "Recipe texts and images are the authors\u2019 expression, protected by copyright", options: { bullet: true, breakLine: true, paraSpaceAfter: 6 } },
    { text: "Recipe collections are protected databases (Dir. 96/9/EC); the sites\u2019 terms forbid reproduction", options: { bullet: true, breakLine: true, paraSpaceAfter: 6 } },
    { text: "The research TDM exception (Dir. 2019/790 art. 3, art. 70-ter LdA) lets Sapienza collect and analyse, not redistribute", options: { bullet: true, breakLine: true, paraSpaceAfter: 6 } },
    { text: "Code is ours to share, but the right to download is each user\u2019s own", options: { bullet: true } },
  ], 8.75, 2.1, 3.8, 3.8, { fontSize: 13 });
  T(s, "Not legal advice: confirm with the university\u2019s legal office before release.", 0.6, 6.25, 12.1, 0.4, { fontSize: 14, italic: true });
}

// =====================================================================
// 27. Takeaways
// =====================================================================
{
  const s = content("Takeaways", "To summarize: the data defines the questions; harmonization, through an ontology, is where value is created; links across domains are only as strong as their weakest point; and provenance is not optional.");
  const t = [
    ["Data defines the questions", "Which sources we collect decides which questions we can answer at all."],
    ["Harmonization creates the value", "An ontology turns 468 recipes from four sources in two languages into one queryable graph."],
    ["Links are as strong as the weakest one", "Linking gastronomy, agronomy and genomics needs explicit identifiers, and coverage is uneven."],
    ["Provenance is not optional", "Keep the source of every value and the reason for every decision."],
  ];
  t.forEach(([h, d], i) => {
    const y = 1.6 + i * 1.2;
    numCircle(s, i + 1, 0.6, y + 0.05, i === 0 ? GOLD : DARK, 0.55);
    T(s, h, 1.5, y, 11, 0.45, { fontFace: "Cambria", fontSize: 19, bold: true, color: DARK });
    T(s, d, 1.5, y + 0.47, 11, 0.45, { fontSize: 15 });
  });
}

// =====================================================================
// 28. Next steps
// =====================================================================
{
  const s = content("Next steps", "Next steps: close the Korean genotype gap, rebalance the Korean recipe set, compute genotypes for Carnaroli and Vialone Nano from raw reads, and harmonize ingredients across sources and languages, aligning them to FoodOn and Wikidata.");
  const n = [
    [RED, "Korean genotypes", "Representative Korean table-rice cultivars from RiceVarMap’s 78 Korean accessions, linked to short-grain rice"],
    [RED, "More Korean recipes", "64 vs 404: add Maangchi, Beyond Kimchee and Korean-language sites"],
    [GOLD, "Carnaroli and Vialone Nano", "Call variants from the raw reads to get comparable genotypes"],
    [GREEN, "Ingredient concepts", "Merge ingredient names across sources and languages; align to FoodOn and Wikidata"],
  ];
  n.forEach(([c, h, d], i) => {
    const x = 0.6 + i * 3.1;
    card(s, x, 1.55, 2.83, 4.3);
    numCircle(s, i + 1, x + 0.25, 1.8, c, 0.5);
    T(s, h, x + 0.25, 2.5, 2.4, 0.8, { fontFace: "Cambria", fontSize: 17, bold: true, color: DARK });
    T(s, d, x + 0.25, 3.4, 2.4, 2.3, { fontSize: 14 });
  });
}

// =====================================================================
// 29. Thank you
// =====================================================================
{
  const s = slideIn("DARK");
  T(s, "Thank you", 0.6, 4.6, 7, 0.9, { fontFace: "Cambria", fontSize: 40, bold: true, color: WHITE });
  T(s, "Questions?", 0.6, 5.5, 7, 0.45, { fontSize: 18, color: WHITE });
  T(s, "Andrea Vitaletti · andrea.vitaletti@uniroma1.it", 0.6, 6.05, 7, 0.4, { fontSize: 14, color: WHITE });
  [["Collect", GOLD], ["Harmonize", GREEN], ["Enrich", PURPLE]].forEach(([t, c], i) => pill(s, t, 8.6, 4.5 + i * 0.87, 2.9, 0.62, c, { fontSize: 16 }));
  s.addNotes("Thank you. Happy to take questions.");
}

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
