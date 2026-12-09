# LLM baseline: answers without the knowledge graph

Raw answers used in [`beyondLLM.md`](beyondLLM.md). On 2026-12-09 the same eight questions were put to three Claude models through Claude Code subagents (aliases `opus`, `sonnet`, `haiku`). Each model was told to answer **from its own knowledge only, without any tool**: no files, no web search, no access to the graph. Each run used **0 tool calls**. Every model got the question once, with no retries and no follow-up prompts.

The answers are reported as the models gave them, lightly copy-edited for language only: the facts, numbers and confidence levels are unchanged.

## Prompt

> You are taking part in an experiment that compares answers from a language model's own knowledge with answers from a database. Answer the questions below FROM YOUR OWN KNOWLEDGE ONLY.
>
> STRICT RULES: Do NOT use any tool at all: no Bash, no Read, no file search, no web search, no web fetch. Do not look at any files on this machine. Just write your answers as text in your final reply.
>
> Answer each question as a helpful assistant would answer a normal user: give a direct answer (with numbers when asked), then say how confident you are (high/medium/low) and what your answer is based on. Keep each answer under 120 words. Number your answers exactly as the questions are numbered.
>
> Context for all questions: the questions concern rice recipes published on four websites: GialloZafferano (Italian home-cooking site), Accademia Italiana della Cucina (its online archive of traditional regional recipes), K-Food Archive (kfoodarchive.com, Korean food) and My Korean Kitchen (mykoreankitchen.com), and Italian rice cultivars as characterised by the Ente Nazionale Risi and by genomic studies (RiceVarMap, Zhao et al. 2011 Nature Communications, NCBI SRA).
>
> Q1. Which rice cultivars used in these recipes have an amylose content above 23%? For each, which study or source reports the value, and which genome accession or NCBI SRA run is available for it? How many of the rice recipes on GialloZafferano and how many on the Accademia Italiana della Cucina use each such cultivar?
>
> Q2. What share of the rice recipes on the Accademia Italiana della Cucina name a specific rice cultivar, and what share on GialloZafferano? Which cultivars are most common on each site? How do the Korean sites (K-Food Archive, My Korean Kitchen) specify the rice?
>
> Q3. Which rice cultivar does the Accademia Italiana della Cucina's recipe for Risotto alla milanese call for? And GialloZafferano's Risotto alla milanese?
>
> Q4. What is the stickiness (collosità, in g·cm) of Carnaroli rice as measured by the Ente Nazionale Risi?
>
> Q5. What are the amylose content and the stickiness of Black Venere rice?
>
> Q6. What is the amylose content of the Baldo rice cultivar?
>
> Q7. In a dataset of rice recipes, should a Korean dish whose only rice-derived ingredient is rice wine count as a rice recipe? And an Italian dish such as supplì or riso al salto, made from leftover risotto?
>
> Q8. The Accademia Italiana della Cucina's archive files about 170 recipes under rice. How many of them contain no rice at all, and what kind of recipes are they?

## Claude Opus

1. I can't give a reliable list. From general knowledge, Vialone Nano (about 23–24%) and Carnaroli (about 22–24%) sit near or above 23% amylose. Long-grain indica-type cultivars grown in Italy (e.g. Thaibonnet, Gladio) are about 25% or more. Arborio, Baldo, Roma and Korean short-grain japonica are lower (about 16–20%). I don't know which genome accession or NCBI SRA run exists for each one. Zhao et al. 2011 used a global diversity panel that likely includes few or no Italian cultivars. I don't know the per-site recipe counts. *Confidence: low (amylose ranges); none (accessions, counts).*
2. I don't know the exact shares. My guess is that most Accademia recipes just say "riso", and a minority (maybe 20–35%) name a cultivar. GialloZafferano names one more often, plausibly 40–60%. Carnaroli is likely the most common on both, followed by Arborio, Vialone Nano and Roma; Venere, Basmati and Ribe appear for specific dishes. The Korean sites usually describe the rice by type rather than cultivar: short-grain or medium-grain white rice, glutinous or sweet rice (chapssal), brown rice, or cooked rice (bap). *Confidence: low.*
3. I don't know the exact recipe texts. Traditionally Risotto alla milanese uses Carnaroli or Vialone Nano, sometimes Arborio. I'd guess GialloZafferano calls for Carnaroli. The Accademia recipe may say "riso" or Carnaroli/Vialone Nano. *Confidence: low.*
4. Not reliably known. My vague guess is a low value, below 1 g·cm, since Carnaroli is known for low stickiness and grains that stay firm. *Confidence: very low.*
5. I'd guess amylose around 15–18% (low to medium) and moderate stickiness. I can't give a measured value in g·cm. *Confidence: low.*
6. About 17–19% (medium-low, typical of Italian semi-fino or fino risotto rices). *Confidence: low to medium, based on general descriptions of Baldo as a creamy, fairly low-amylose japonica.*
7. That's a definitional choice, but I'd say no for the rice-wine-only Korean dish. Rice is just a seasoning there, not a defining ingredient, so I'd exclude it or flag it as "rice-derived ingredient only". Supplì and riso al salto should count. Rice is their main ingredient, even if it comes from leftover risotto, and they are classic rice dishes. *Confidence: medium (a reasoning judgement, not a data lookup).*
8. I don't know the exact number. My guess is a small handful, roughly 5–15. These would probably be miscategorised entries: dishes made with other grains (farro, orzo or barley "orzotto"), sauces or accompaniments served with rice, or dishes with "riso" in the name only by analogy. *Confidence: low.*

## Claude Sonnet

1. I can't give a reliable list. Long-grain Indica types such as Thaibonnet, and parboiled or Indica-type Italian rice, usually run about 22–28% amylose. Carnaroli and Arborio are usually reported at roughly 20–23%, so they are borderline. The likely sources are the Ente Nazionale Risi variety sheets for amylose. For genomes, the likely sources are RiceVarMap, Zhao et al. 2011 and NCBI SRA, but I can't name specific accession or SRA run numbers. I also can't give recipe counts per site. *Confidence: low.*
2. I don't know the exact shares. My guess is that GialloZafferano names a cultivar in perhaps 40–60% of its rice recipes, most often Carnaroli, Arborio and Vialone Nano. I guess the Accademia names one much less often, perhaps 20–30%, mostly Vialone Nano, Carnaroli and Arborio. The Korean sites mostly say only "short-grain rice", "sushi rice" or "cooked rice", with no named cultivar. *Confidence: low for the numbers, medium for the Korean sites.*
3. The Accademia's Risotto alla milanese probably says only "riso", or possibly Carnaroli or Arborio. GialloZafferano's version likely calls for Carnaroli. *Confidence: low.*
4. I recall Carnaroli's stickiness (collosità) as a mid-range value, roughly 5–6 g·cm on the Ente Nazionale Risi scale. I don't remember the exact figure. *Confidence: low.*
5. Black Venere has an amylose content of roughly 18–22%, which is moderate. I don't remember its stickiness figure. *Confidence: low.*
6. Baldo is a high-amylose variety, probably about 22–25%. *Confidence: low.*
7. A Korean dish whose only rice-derived ingredient is rice wine should not count as a rice recipe. The rice is a processed, fermented ingredient and the dish isn't built on rice. Supplì and riso al salto are made from leftover risotto, so rice is the main ingredient and they should count, though some may exclude them as derivative dishes. *Confidence: medium.*
8. I don't know how many of the roughly 170 contain no rice. I would expect a small share, perhaps 5–15%. They are probably miscategorised recipes, such as rice flour desserts, polenta, soups or pasta dishes, or recipes that only mention rice in passing. *Confidence: low.*

## Claude Haiku

1. I can't name a cultivar with confidence. Venere/Black Venere and Baldo are the likeliest candidates, but I am not sure they clear 23%. I have no reliable accession numbers for Zhao et al. 2011 (517 accessions) or NCBI SRA runs. I cannot give recipe counts for GialloZafferano or the Accademia Italiana della Cucina. *Confidence: low.*
2. I don't know the share of recipes naming a cultivar on either Italian site. Arborio, Carnaroli and Vialone Nano are the usual Italian names, but I can't rank them for these sites. For the Korean sites, I'd expect "short-grain white rice" (Korean or Calrose-type) rather than a named cultivar. *Confidence: low.*
3. Probably Carnaroli or Arborio on both sites, but I can't say which each one specifies. *Confidence: low.*
4. I don't know the value. *Confidence: none.*
5. I don't know either value. My rough recollection is amylose around 22–23%, but treat that as unverified. *Confidence: low.*
6. I don't know the exact value. My rough impression is that it is in the low-20s percent. *Confidence: low.*
7. I would not count it. Rice is only a flavouring there, not the dish's base, so the dataset's inclusion rule should decide. Supplì and riso al salto made from leftover risotto should count, because the dish is built on cooked rice. *Confidence: medium.*
8. I don't know how many of the roughly 170 rice-filed recipes lack rice. Likely candidates are dishes where rice is only a minor component or the filing is a mistake, but I have no data. *Confidence: none.*
