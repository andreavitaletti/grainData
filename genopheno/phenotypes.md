https://ricevarmap.ncpgr.cn/v3/phenos/?module=phenotype

data from https://www.nature.com/articles/ncomms1467

The **Quality** section on the RiceVarMap v3.0 Phenotype page contains **25 distinct traits** (checked against the live page on 2026-11-26):
1. **Grain weight**
2. **Spikelet length**
3. **Awn Length (cm)**
4. **Grain Length (mm)**
5. **Grain Width (mm)**
6. **Grain thickness**
7. **100-Grain Weight (g)**
8. **1000-Grain Weight (g)**
9. **Alkali Spreading Value**
10. **Amylose Content (%)**
11. **Awn Presence**
12. **Brown Rice Surface Area (mm^2)**
13. **Brown Rice Volume (mm^3)**
14. **Brown Rice Width (mm)**
15. **Chalkiness Degree (%)**
16. **Chalky Grain Percentage (%)**
17. **Gel Consistency (mm)**
18. **Grain Water Content (%)**
19. **Protein Content (%)**
20. **Seed Color**
21. **Seed Surface Area (mm^2)**
22. **Seed Volume (mm^3)**
23. **Taste Score of Cooked Grain**
24. **Whiteness Degree of Complete Grain**
25. **Whiteness Degree of Dead Grain**

### Where each trait comes from

Not every trait is measured on rice that matters for Italian or Japanese
cooking. Before reading a trait gastronomically, check which population it
was measured on:

| Trait(s) | Study and population in RiceVarMap | Includes Italian / Japanese varieties? |
|---|---|---|
| Grain weight, Spikelet length, Awn length, Grain length/width, Grain thickness | Xie et al. 2015 (legacy traits: All, Indica All, Japonica All, Aus) | mostly Chinese accessions |
| Amylose, Alkali Spreading Value, Awn Presence, Seed Color, Seed and Brown Rice size traits, Grain Width | Zhao et al. 2011, world collection (413 accessions) | **yes**: 7 Italian and 19 Japanese accessions |
| Amylose, Protein, Grain Water Content, Taste Score, Whiteness (complete and dead grain), 1000-grain weight, grain size | Li et al. 2020, Chinese japonica grown in North-East China | no |
| Amylose, Awn length | Wei et al. 2021, All | a few (Nipponbare; one doubtful Arborio) |
| **Chalkiness Degree, Chalky Grain Percentage, Gel Consistency**, Alkali Spreading Value, Amylose, grain size | Huang et al. 2015, Chinese **F1 hybrids**, 97% indica × indica | no |
| 100-Grain Weight | Wang et al. 2018, All | — |

Two consequences:

- **Chalkiness and Gel Consistency exist only for Chinese hybrid rice.** They
  say nothing about Italian risotto rice or its *perla*.
- **Protein, Taste Score and Whiteness exist only for North-East Chinese
  japonica.** For protein in Italian and Japanese varieties use
  `zhao2011_phenotypes.csv` (see below), which RiceVarMap does not show.

---

The 25 Quality traits group into four functional categories based on how they shape cooking behavior, texture, flavor, and visual appeal. Statements marked *(hypothesis)* are plausible but have no source in this folder and should not be relied on without one.

### 1. Starch & Cooking Texture (Creaminess, Stickiness & Cooking Time)

* **Amylose Content (%):** The main genetic driver of how firm or sticky the cooked *grain* is. The usual classes are waxy (~0–5%), very low (~5–12%), low (~12–20%), intermediate (~20–25%) and high (>25%). The lower the amylose, the softer and stickier the grains; the higher, the firmer and more separate. Amylose describes the grain, **not the dish**: dishes that look alike on this axis can be completely different, because technique matters as much as the variety.
  * **Waxy / glutinous (~0–5%):** grains fuse into a chewy, gluey mass (sticky rice, mochi, Asian rice desserts). In Zhao 2011 the Japanese *mochi* accessions (Haginomae Mochi, Tokyo Shino Mochi, Rikuto Kemochi) have 0.06–1.1% amylose.
  * **Sushi (short-grain temperate japonica, low amylose, ~14–19% in RiceVarMap data; see [Amylose check](#amylose-check-against-ricevarmap-data)):** grains are **sticky enough to cohere** when shaped, yet each stays **intact, glossy and distinct**. The dish is *not* creamy. The rice is washed to remove surface starch, cooked by absorption without stirring, and dressed with vinegar.
  * **Risotto (Italian japonica such as Arborio, Carnaroli and Vialone Nano; in RiceVarMap data the Italian accessions are all low amylose, 14.4–16.3%, overlapping sushi rice):** the **creaminess is in the sauce, not the grain**. It comes from technique: the rice is *not* washed, it is toasted, stock is added gradually while stirring so the grains rub off their surface starch, and the dish is finished with butter and cheese (*mantecatura*). The grain itself must stay firm (*al dente*). Higher amylose is often said to help a grain resist overcooking (and Carnaroli is often described as higher in amylose than Arborio), but this **could not be verified** in RiceVarMap: Carnaroli is not in the data and the only Arborio record is doubtful.
  * **High amylose (>25%):** dry, fluffy, separate grains that firm up as they cool (pilaf, biryani, fried rice).
  * For risotto, the variables that matter beyond amylose are **grain size/boldness** and the **chalky core (*perla*)**, which absorbs liquid and releases starch, together with **surface starch release**. For sushi, they are **cohesiveness, gloss and taste**. Amylose alone cannot tell these two uses apart, but **grain size can** (see [Italian vs Japanese accessions](#italian-vs-japanese-accessions-zhao-2011)).
* **Gel Consistency (mm):** Length of the gel formed by milled rice flour after cooking in alkali and cooling. A long gel (soft, >60 mm) means cooked rice that stays **softer after cooling**; a short gel (hard) means rice that hardens as it cools. It discriminates mainly **among high-amylose rices**; low-amylose rices (sushi, risotto) almost always have a soft gel. *Data: only Huang 2015 Chinese F1 hybrids.*
* **Alkali Spreading Value:** Indicates the gelatinization temperature (GT) of the starch. Higher values (6–7) mean low GT, i.e. starch that gelatinizes at lower temperatures and **cooks faster**. *(Hypothesis:* lower GT also means faster starch release into the cooking liquid and so more creaminess.) In Zhao 2011, Italian accessions have slightly lower values (median 6.25) than Japanese ones (6.7).
* **Taste Score of Cooked Grain:** In RiceVarMap this comes from Li et al. 2020, and it is **probably an instrumental estimate, not a sensory panel score**. Amylose, protein, water content and taste score were measured on exactly the same samples at each of the four sites, and amylose + protein + water explain **50–78% of the variance** of the taste score (linear fit, R² 0.50 Heihe, 0.78 Jiamusi, 0.74 Minzhu, 0.52 Wuchang). This is typical of rice taste analyzers that estimate palatability from near-infrared composition. Check the Methods of Li et al. 2020 before relying on it. In this dataset the taste score **falls with protein** (r = −0.65 to −0.87) and **rises with amylose** (r = +0.51 to +0.83). It is therefore not independent evidence about gloss or softness, and should not be combined with amylose and protein as if it were a separate measurement.

### 2. Grain Dimensions & Weight (Mouthfeel & Sauce Absorption)

* **Grain Length (mm), Grain Width (mm), & Grain Thickness:** Define the grain class (short/round, medium, or long/slender). Long, slender grains (typically indica) resist breakage and stay distinct. Among short/medium japonica grains, shape points to very different uses. Large, bold Italian risotto grains (Arborio, Carnaroli) have a big surface that, **when stirred**, releases starch to build a creamy sauce around an *al dente* core. Small, short, rounded sushi grains are meant to **cohere without turning creamy**. Shape tells you the grain's potential; the creaminess itself comes from the cooking method. *Note:* the Zhao 2011 "Grain Width" in RiceVarMap is the width of the **paddy grain with its hull** (Zhao's "Seed width"), not of the milled grain.
* **Grain Weight, 100-Grain Weight (g), & 1000-Grain Weight (g):** Reflect grain size and plumpness. *(Hypothesis:* heavier, denser grains hold their shape better during long simmering or stirring.)
* **Brown Rice Width (mm), Brown Rice Surface Area ($\text{mm}^2$), & Brown Rice Volume ($\text{mm}^3$):** Size of the dehulled (brown) grain, the closest measure in RiceVarMap to the grain that is cooked. Brown Rice Volume clearly separates Italian from Japanese accessions (median 8.7 vs 5.8 mm³). *(Hypothesis:* a larger surface relative to volume means more bran per gram, hence more chewiness and longer water absorption in whole-grain rice.)
* **Spikelet Length, Seed Surface Area ($\text{mm}^2$), & Seed Volume ($\text{mm}^3$):** Measure the **paddy grain with its hull** ("seed" in Zhao 2011). Relevant to milling yield; only indirectly to cooking.

### 3. Appearance, Milling Integrity & Broth Clarity

* **Chalkiness Degree (%) & Chalky Grain Percentage (%):** Chalky (opaque white) areas inside the kernel are where starch granules are loosely packed, with air spaces between them. *Chalky Grain Percentage* is the share of grains that have any chalk; *Chalkiness Degree* also takes into account how large the chalky area is. Whether chalk is a defect or a virtue **depends on the dish and on where the chalk sits**:
  * **A defect for most uses** (sushi, long-grain table rice, pilaf): chalky grains break more during milling, look dull and cook unevenly. Loose fragments shed starch too early, which makes sushi rice pasty instead of glossy and distinct, and turns grains mushy or broth cloudy. This is why rice breeding and grading usually aim for low chalkiness.
  * **A virtue for risotto:** traditional Italian risotto varieties (Arborio, Carnaroli, Vialone Nano) are prized for a **central chalky core, the *perla***, surrounded by a firm, translucent outer layer. While the rice is stirred with hot stock, the loosely packed core absorbs liquid and flavor and helps release starch into the sauce, building the creaminess. The compact outer layer keeps the grain intact and *al dente*.
  * **Position matters:** a well-defined **central** *perla* is desirable in risotto rice. Chalk spread unevenly through the grain, or in the belly or back of the kernel (typical of heat stress during grain filling), weakens the grain and is a defect even in risotto varieties.
  * *Caveats for the data:* (1) RiceVarMap's chalkiness traits measure *how much* chalk there is, not *where* it is, so they cannot tell a desirable *perla* from defective chalk. (2) They are available **only for Chinese F1 hybrids** (Huang 2015, almost all indica × indica), so they cannot be used for risotto rice at all. (3) The values are fractions (median 0.06), not percentages, despite the "(%)" in the trait name.
* **Whiteness Degree of Complete Grain & Whiteness Degree of Dead Grain:** Whiteness as read by a whiteness meter on milled grain. Whiteness is **not translucency**: it goes up with chalkiness and with how heavily the rice is polished, so a whiter sample is often a *more opaque* one. "Dead grain" most likely refers to immature, opaque kernels. For table and sushi rice, translucent, glossy grains are preferred; in risotto rice a white core is expected because of the *perla*, so whiteness should not automatically count as good or bad. *Data: only Li 2020 North-East Chinese japonica.*
* **Seed Color:** **Not the color of the bran.** RiceVarMap's Seed Color is Zhao 2011's *Seed color* (8 of 377 accessions coded 1), which is a different column from Zhao's *Pericarp color* (34 coded 1). Since Zhao uses "seed" for the paddy grain with its hull, Seed Color is most likely the **hull color**, which is removed before cooking and has no culinary role.
* **Pericarp color (not in RiceVarMap; in `zhao2011_phenotypes.csv`):** the color of the bran layer of brown rice. This is the trait that matters in the kitchen: red, purple or black pericarp (anthocyanins, proanthocyanidins) gives colored whole-grain rice, with a firmer bite and earthy or nutty notes. In Zhao 2011 it is common in **aus** (21 of 55) and rare in temperate japonica (1 of 88); none of the Italian or Japanese accessions has a colored pericarp.

### 4. Nutritional Composition, Moisture & Field/Milling Traits

* **Protein Content (%):** Higher protein forms a tighter matrix around starch granules, slowing water penetration. This gives cooked rice a **firmer, slightly chewier bite** and reduces stickiness compared to lower-protein varieties with the same amylose level. In RiceVarMap protein is measured only by Li 2020; Zhao 2011 also measured it (`zhao2011_phenotypes.csv`), and there the **Italian accessions have more protein than the Japanese ones** (median 9.1% vs 8.5%; Koshihikari 7.5%, Nipponbare 7.3–7.6%).
* **Grain Water Content (%):** Moisture of the grain sample at the time of measurement. It matters mostly as a correction factor for the other composition measurements (and for the taste score, see above). Grain stored at the right moisture is less prone to fissures and breaks less when cooked, but the value says little about the variety itself.
* **Awn Length (cm) & Awn Presence:** Refer to the bristle-like extension on the outer husk of the raw paddy. While removed during hulling and having no direct flavor effect, awns are an agronomic trait affecting **harvesting and mechanical milling efficiency**.

---

## Amylose check against RiceVarMap data

To check the amylose ranges given above for sushi and risotto rice, we
downloaded every *Amylose Content (%)* dataset in the RiceVarMap v3 phenotype
module [1] using `download_qualities.py` (see `README.md`). We then summarised
the values by study and subpopulation, and looked up well-known sushi and
risotto cultivars by name. Data were retrieved on 2026-11-23 and the
statistics re-checked on 2026-11-26.

### Data used

| Study | Population in RiceVarMap | Cultivars with a value |
|---|---|---|
| Zhao et al. 2011 [2] | All (diverse world collection) | 401 |
| Li et al. 2020 [3] | Japonica All, grown in 2015 at Heihe, Jiamusi, Minzhu and Wuchang (China) | 371–408 per site |
| Wei et al. 2021 [4] | All | 317 |
| Huang et al. 2015 [5] | F1 hybrids | 1,128 (values are fractions, see below) |

### Results by subpopulation

The Li 2020 counts below exclude one "Intermediate" cultivar per site at
Jiamusi, Minzhu and Wuchang.

| Study | Subpopulation | n | Median (%) | Middle 50% (%) |
|---|---|---|---|---|
| Zhao 2011 [2] | Temperate japonica | 94 | 16.3 | 14.9–18.4 |
| Zhao 2011 [2] | Tropical japonica | 94 | 21.1 | 19.2–22.6 |
| Zhao 2011 [2] | Indica | 83 | 23.8 | 22.9–25.1 |
| Zhao 2011 [2] | Aus | 55 | 25.0 | 24.4–25.7 |
| Li 2020 [3], Heihe | Temperate japonica | 408 | 17.1 | 16.1–17.9 |
| Li 2020 [3], Jiamusi | Temperate japonica | 370 | 14.5 | 12.7–15.7 |
| Li 2020 [3], Minzhu | Temperate japonica | 385 | 15.7 | 14.0–16.5 |
| Li 2020 [3], Wuchang | Temperate japonica | 372 | 15.5 | 14.2–16.5 |
| Wei 2021 [4] | Temperate japonica | 60 | 14.8 | 13.6–15.5 |
| Wei 2021 [4] | Tropical japonica | 65 | 19.3 | 13.7–20.8 |
| Wei 2021 [4] | Indica | 144 | 23.5 | 16.8–24.5 |
| Wei 2021 [4] | Aus | 30 | 23.4 | 22.8–23.8 |
| Huang 2015 [5] (×100) | Indica × indica F1 | 1,089 | 21 | 17–22 |
| Huang 2015 [5] (×100) | Japonica × japonica F1 | 24 | 17 | 16–17 |
| Huang 2015 [5] (×100) | Indica × japonica F1 | 15 | 16 | 15–16 |

### Named cultivars

Country of origin is taken from Zhao 2011 Supplementary Data 1
(`41467_2011_BFncomms1467_MOESM476_ESM.xls`).

| Use | Cultivar | Country | Subpopulation | Amylose (%) | Source |
|---|---|---|---|---|---|
| Sushi / Japanese table rice | Koshihikari | Japan | Temperate japonica | 15.5 | Zhao 2011 [2] |
| Sushi / Japanese table rice | Nipponbare | Japan | Temperate japonica | 18.2, 19.2 (two accessions) | Zhao 2011 [2] |
| Sushi / Japanese table rice | Nipponbare | — | Temperate japonica | 15.4 | Wei 2021 [4] |
| Italian risotto | Baldo | Italy | **Admixed** | 14.4 | Zhao 2011 [2] |
| Italian risotto (old variety) | Vialone (parent of Vialone Nano, not the same variety) | Italy | Temperate japonica | 15.5 | Zhao 2011 [2] |
| Italian risotto (old variety) | Maratelli | Italy | Temperate japonica | 16.0 | Zhao 2011 [2] |
| Italian | Agostano, Romeo, Razza 77, Rinaldo Bersani | Italy | Temperate japonica (Rinaldo Bersani: Admixed) | 15.0–16.3 | Zhao 2011 [2] |
| European, not Italian | Romanica | **Hungary** | Temperate japonica | 18.4 | Zhao 2011 [2] |
| European, not Italian | Italica Carolina | **Poland** | Temperate japonica | 20.2 | Zhao 2011 [2] |
| Italian risotto | Arborio | — | labelled *indica* (doubtful) | 22.2 | Wei 2021 [4] |
| Italian risotto | Carnaroli | — | — | not present in any dataset | — |

### Italian vs Japanese accessions (Zhao 2011)

Values from `zhao2011_phenotypes.csv`. Medians, with the range in brackets.
"Japanese" excludes the three waxy (*mochi*) accessions.

| Trait | Italy (n = 7) | Japan, non-waxy (n = 14–16) |
|---|---|---|
| Amylose (%) | 15.5 (14.4–16.3) | 14.9 (8.6–21.0) |
| Protein (%) | 9.1 (8.3–10.1) | 8.5 (7.3–9.1) |
| Alkali spreading value | 6.3 (6.0–6.8) | 6.7 (6.3–7.0) |
| Brown rice length (mm) | 6.2 (5.7–7.0) | 5.2 (4.5–6.1) |
| Brown rice width (mm) | 3.2 (3.0–3.4) | 2.9 (2.7–3.1) |
| Brown rice volume (mm³) | 8.7 (7.7–9.4) | 5.8 (5.1–6.7) |
| Colored pericarp | 0 of 7 | 0 of 14 |

Amylose does not separate the two groups, but **grain size does**: Italian
grains are about 50% larger in volume, with no overlap between the two ranges.
Italian accessions also have somewhat more protein. Both points fit the idea
that risotto rice is defined by a large, firm grain rather than by its starch
type. With 7 Italian accessions, none of them Arborio or Carnaroli, this is an
indication, not a result.

### Findings

1. **Temperate japonica (the group that includes both sushi and Italian
   risotto rice) is consistently low in amylose.** Medians are 14.5–17.1%
   across three independent studies, compared with 23–25% for indica and
   aus [2–4]. The sushi range is better stated as **~14–19%** than 15–20%.
2. **Italian risotto varieties overlap sushi varieties in amylose.** Baldo,
   Vialone and Maratelli (14–16%) are in the same range as Koshihikari
   (15.5%) [2]. Amylose alone cannot tell risotto rice from sushi rice; grain
   size can (see table above), together with the chalky *perla* and, above
   all, cooking technique.
3. **"Carnaroli has more amylose than Arborio" could not be verified.**
   Carnaroli is absent, and the single Arborio record [4] is labelled
   *indica*, which is botanically wrong for Arborio. It may be a mislabelled
   or different accession. This claim needs a dedicated literature source.

### Caveats

- **Single measurements:** most named cultivars are one accession, measured
  in one place and year. A germplasm accession's name may not match the
  modern commercial variety of the same name.
- **Growing environment:** the same Li et al. 2020 population [3] has medians
  from 14.5% to 17.1% depending on the site. Differences of 2–3 points
  between cultivars can therefore come from the environment alone.
- **Measurement methods** differ between studies, so values should be
  compared within a study rather than across studies.
- **Huang et al. 2015 [5] reports fractions, not percentages:** its values
  are 0.1–0.3 (median 0.21 for indica × indica, 0.17 for japonica ×
  japonica). Multiplied by 100 they match the other studies, so the table
  above shows them ×100. The same applies to its chalkiness values. Huang's
  population is Chinese hybrid rice and contains no risotto or sushi
  varieties.

### References

1. RiceVarMap v3, Phenotype module. National Key Laboratory of Crop Genetic
   Improvement, Huazhong Agricultural University.
   <https://ricevarmap.ncpgr.cn/v3/phenos/?module=phenotype> (accessed 2026-11-23 and 2026-11-26).
2. Zhao K, et al. Genome-wide association mapping reveals a rich genetic
   architecture of complex traits in *Oryza sativa*. *Nature Communications*
   (2011). doi:[10.1038/ncomms1467](https://doi.org/10.1038/ncomms1467).
   PMID [21915109](https://pubmed.ncbi.nlm.nih.gov/21915109/).
3. Li X, et al. Analysis of genetic architecture and favorable allele usage of
   agronomic traits in a large collection of Chinese rice accessions.
   *Science China Life Sciences* (2020).
   doi:[10.1007/s11427-019-1682-6](https://doi.org/10.1007/s11427-019-1682-6).
   PMID [32303966](https://pubmed.ncbi.nlm.nih.gov/32303966/).
4. Wei X, et al. A quantitative genomics map of rice provides genetic insights
   and guides breeding. *Nature Genetics* (2021).
   doi:[10.1038/s41588-020-00769-9](https://doi.org/10.1038/s41588-020-00769-9).
   PMID [33526925](https://pubmed.ncbi.nlm.nih.gov/33526925/).
5. Huang X, et al. Genomic analysis of hybrid rice varieties reveals numerous
   superior alleles that contribute to heterosis. *Nature Communications*
   (2015). doi:[10.1038/ncomms7258](https://doi.org/10.1038/ncomms7258).
   PMID [25651972](https://pubmed.ncbi.nlm.nih.gov/25651972/).
