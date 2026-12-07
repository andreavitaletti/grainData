# GialloZafferano rice recipes that are not really Italian

Source: the original `ricette_riso.json` (328 recipes). The 79 recipes listed here were moved to `ricette_riso_non_italiane.json`; 249 remain in `ricette_riso.json`. `idx` is the (0-based) position in the original JSON list and is no longer valid; `source_id` is the field of the same name. Titles are given as they appear on GialloZafferano.

The classification was done by hand, from title and ingredients, in three levels:

1. **Dishes of foreign origin**: traditional recipes of other cuisines, recognizable by name.
2. **Fusion / foreign inspiration**: Italian title, but a technique or characteristic ingredients from other cuisines (curry, soy sauce, sushi rice, pilaf...).
3. **Borderline cases**: an Italian base with a marginal foreign element, or rice used only as a secondary ingredient.

## 1. Dishes of foreign origin

### Japan (sushi and related dishes)

| idx | source_id | Title | Notes |
|---|---|---|---|
| 6 | 275 | Onigiri | onigiri |
| 20 | 851 | Temaki di salmone | temaki |
| 31 | 1172 | Maki di kiwi e salmone | maki |
| 126 | 1689 | Riso per sushi | seasoned sushi rice |
| 265 | 3305 | Cirashi Sushi | chirashi sushi |
| 292 | 5862 | Sushi fatto in casa | sushi rice |
| 295 | 5884 | Uramaki | uramaki |
| 298 | 5900 | Hosomaki | hosomaki |
| 300 | 5913 | Nigiri | nigiri |
| 303 | 5936 | Sushi vegetariano | vegetarian maki |
| 304 | 5950 | Futomaki | futomaki |
| 307 | 5980 | Temaki | temaki |
| 319 | 6048 | Gunkanmaki | gunkanmaki |
| 324 | 6072 | Hosomaki vegetariano | hosomaki |

### China

| idx | source_id | Title | Notes |
|---|---|---|---|
| 21 | 879 | Zongzi | zongzi, glutinous rice parcels in bamboo leaves |
| 34 | 1218 | Riso alla cantonese | Cantonese fried rice (yangzhou chao fan) |

### South-East Asia

| idx | source_id | Title | Notes |
|---|---|---|---|
| 136 | 1786 | Nasi Goreng | nasi goreng (Indonesia) |
| 281 | 5142 | Sticky rice | mango sticky rice (Thailand) |

### Hawaii (poke)

| idx | source_id | Title | Notes |
|---|---|---|---|
| 181 | 2117 | Poke bowl di salmone e frutta |  |
| 196 | 2219 | Poke bowl vegetariano |  |
| 308 | 5981 | Poke di pollo |  |
| 312 | 6004 | Poke di salmone |  |
| 313 | 6007 | Poke di tonno |  |

### Indian subcontinent / Middle East

| idx | source_id | Title | Notes |
|---|---|---|---|
| 282 | 5184 | Budino di riso allo zafferano | like kheer / sholeh zard: rose water, cardamom, pistachios |
| 299 | 5905 | Dahl di lenticchie rosse | dal with basmati rice |
| 306 | 5968 | One-pot di pollo biryani | biryani |
| 12 | 511 | Involtini in foglie di vite | dolmades / sarma: stuffed vine leaves (Greece, Turkey, Levant) |
| 270 | 3553 | Riso pilaf | pilaf (Turkish-Persian area, via French cuisine) |

### Spain (paella)

| idx | source_id | Title | Notes |
|---|---|---|---|
| 37 | 1233 | Paella de marisco |  |
| 59 | 1344 | Paella alla valenciana |  |
| 95 | 1520 | Paella vegetariana |  |
| 192 | 2199 | One-pot paella vegetariana di riso rosso |  |
| 314 | 6014 | Paella di pollo, peperoni e piselli |  |

### Africa

| idx | source_id | Title | Notes |
|---|---|---|---|
| 261 | 3076 | Pollo yassa | yassa (Senegal) |
| 267 | 3326 | Stufato speziato di pollo e arachidi | chicken and peanut stew, like maafe / groundnut stew (West Africa) |

### The Americas

| idx | source_id | Title | Notes |
|---|---|---|---|
| 203 | 2262 | Gallo pinto | gallo pinto (Costa Rica, Nicaragua) |
| 301 | 5924 | Jambalaya | jambalaya (Louisiana, USA) |
| 302 | 5925 | Lomo saltado | lomo saltado (Peru, chifa cuisine) |
| 271 | 3855 | Torta Mars | cake with Mars bars and puffed rice (Anglo-American no-bake dessert) |
| 272 | 3923 | Barrette al riso soffiato e cioccolato | bars like Rice Krispies treats (USA) |

## 2. Fusion / foreign inspiration

### Curries and spiced dishes with an Asian character

| idx | source_id | Title | Notes |
|---|---|---|---|
| 62 | 1372 | Curry vegetariano con zucca e ceci | curry with basmati rice |
| 123 | 1645 | Riso al curry | curried basmati rice |
| 148 | 1835 | Riso venere al curry | curried black Venere rice |
| 232 | 2524 | Zuppa di pollo con riso basmati | soup with coconut milk, lemongrass, garam masala |
| 249 | 2621 | Riso al cardamomo con melanzane | cardamom basmati rice |
| 258 | 2856 | Straccetti di pollo al curry | chicken curry with basmati rice |
| 259 | 3027 | Filetto di merluzzo allo zenzero | basmati rice with coconut milk and curry |
| 294 | 5883 | Pollo e gamberi al curry con riso basmati | curry with basmati rice |
| 317 | 6040 | Curry di rana pescatrice | curry with spiced rice (star anise, cloves) |

### Stir-fried rice / bowls with Asian seasonings (soy sauce, sesame, ginger, miso...)

| idx | source_id | Title | Notes |
|---|---|---|---|
| 169 | 1996 | Riso saltato con tonno | rice stir-fried with soy sauce |
| 204 | 2271 | Riso integrale tiepido | soy sauce, sesame |
| 207 | 2275 | Riso saltato con gamberi e anacardi | rice stir-fried with lemongrass and soy |
| 246 | 2605 | Insalata di riso primavera | miso, soy sauce, rice vinegar |
| 260 | 3038 | Salmone glassato al miele | honey and soy glaze, basmati rice |
| 263 | 3255 | Manzo piccante con peperoni e germogli di soia | beef stir-fried with bean sprouts and soy sauce |
| 310 | 5986 | Bowl di salmone, avocado e croccante di pane | bowl |
| 311 | 6001 | Bowl di riso e salmone al vapore | bowl with edamame and soy sauce |
| 321 | 6067 | Insalata di riso con salmone tataki e rucola | salmon tataki, soy sauce, sesame oil |

### Fusion with sushi rice or sushi techniques

| idx | source_id | Title | Notes |
|---|---|---|---|
| 11 | 485 | Sushi all'italiana | "Italian-style sushi" |
| 23 | 935 | Bocconcini di salmone con insalata al pompelmo | sushi rice and rice vinegar |
| 284 | 5286 | Sushi dolce con confetture miste | sweet sushi |

### Other dishes with an international approach

| idx | source_id | Title | Notes |
|---|---|---|---|
| 194 | 2207 | Insalata di riso mango e ananas | tropical salad with mango, pineapple and feta |
| 244 | 2601 | Insalata di riso alla greca | "Greek-style" salad with feta and Greek olives |
| 251 | 2626 | Burger di cereali e riso rosso con hummus di avocado | burger with avocado hummus and tahini |
| 262 | 3088 | Salmone agli agrumi con riso pilaf | pilaf rice |
| 269 | 3482 | Grilled beef speziato con riso pilaf e verdure primaverili | grilled beef with pilaf rice |
| 316 | 6035 | Aragosta allo Champagne con riso pilaf | lobster in Champagne with pilaf rice (French cuisine) |
| 268 | 3473 | Spiedini rustici con riso allo zafferano | saffron basmati rice with cloves, pilaf style |
| 320 | 6049 | Burger di riso e barbabietola con salsa di Grana Padano | veggie burger in a bun |

## 3. Borderline cases

| idx | source_id | Title | Notes |
|---|---|---|---|
| 17 | 796 | Alette di pollo | breaded chicken wings with black Venere rice and ketchup: the rice is a side dish |
| 152 | 1868 | Riso gratinato alle verdure | rice gratin with soy sauce and ginger |
| 175 | 2058 | Riso orzo e farro in salsa di peperoni e tofu | grains with tofu |
| 318 | 6043 | Riso con tofu saltato piccante | basmati rice with stir-fried tofu |
| 4 | 229 | Bicchierini di riso venere e spada | fresh ginger, but an Italian base |
| 218 | 2391 | Risotto radicchio, noci e Sbrinz DOP | risotto with Sbrinz (Swiss cheese) |
| 223 | 2448 | Risotto pere e Tête de Moine | risotto with Tête de Moine (Swiss cheese) |
| 266 | 3312 | Quaglie con mantello di pancetta e riso | quails with spiced basmati rice (cloves) |
| 285 | 5304 | Merendine ai cereali soffiati e cioccolato | snack bars with puffed rice |
| 286 | 5463 | Mousse alla nocciola e cuore ai 5 luppoli | mousse with puffed rice |

## Summary

- Foreign origin: 40
- Fusion / foreign inspiration: 29
- Borderline cases: 10
- Total flagged: 79 of 328

Note: Italian regional recipes with unusual names or ingredients were not flagged (e.g. *Ravioli ris e coi*, *Canederli di riso*, *Paniscia*, *Tiella barese*, *Sartù*). The same goes for Italian risottos with a single exotic ingredient (turmeric, liquorice, Sichuan pepper...).
