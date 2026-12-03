# Model writing patterns

Reference for revising drafts toward the user's own voice. It lists habits that language models repeat more often than people do. No single item proves who wrote a text, and this is not a detector or a way to evade one. Patterns change with every model version; this edition reflects published evidence up to December 2026.

## How to use it

1. Revise in priority order: conversation residue, content, structure, format, vocabulary.
2. Rewrite the whole sentence. Replacing "crucial" with "vital" keeps the pattern.
3. When a sentence needs a fact the user has not supplied, ask for it or leave the claim out. Never invent it.
4. A preference the user confirmed during calibration wins over anything on this list.

## 1. Conversation residue

Phrases meant for a chat that end up in the finished text: "I hope this helps", "Great question!", "Let me know if you'd like…", "Here is a…"; in Spanish «Espero que te sea útil», «¡Excelente pregunta!», «Si quieres, puedo…». Delete them [1][8].

## 2. Content

| Pattern | Example | Revision |
|---|---|---|
| Inflated significance | "marks a pivotal moment", "plays a crucial role", «marca un antes y un después» | State what changed, how much and when. |
| Vague authority | "experts agree", "studies show", «los expertos coinciden» | Name the source or remove the claim. |
| Participle tail | "…, highlighting its importance", «…, consolidando su posición» | Cut it or make it a sentence with a subject. |
| Generic benefit | "enables better decisions" with no example | Give the concrete case or drop it. |
| Unprompted reassurance | "And that's okay.", «y eso está bien» | Trust the reader. |

## 3. Structure

| Pattern | Example | Revision |
|---|---|---|
| Corrective contrast | "It's not just X, it's Y", "Y rather than X", «No se trata solo de X, sino de Y», «más que un X» | State Y. Keep X only if the reader actually believes it. This pattern grew fastest in 2026 [4][7]. |
| Source disclaimer | "should be treated as X rather than Y", "the available information does not establish…" | Once, where the doubt is real. |
| Rhetorical question answered at once | "The result? Happier clients." | Make the statement. |
| Forced groups of three | "innovation, efficiency and sustainability" | List as many items as really exist. |
| Dramatic fragments and punchlines | "More loyalty. More growth.", a short quotable line closing each paragraph | Fold into a full sentence or cut. |
| Template opening or closing | "In today's fast-paced world…", "In conclusion…", «En el mundo actual…», «En definitiva…» | Start with the fact; stop when the information ends. |
| Uniform rhythm | Every sentence about the same length | Mix short and long sentences as the content allows. |

## 4. Format

Bold-label bullet lists ("**Speed:** …"), headings in Title Case (a calque in Spanish), decorative emoji in headings or bullets, bold on many phrases, and bullet lists used for arguments that need connected prose.

## 5. Vocabulary

Words count only in clusters; one occurrence means nothing.

- **English:** delve, tapestry, testament, intricate, pivotal, showcase, underscore, boast (for "has"), vibrant, garner, interplay, meticulous, bolster, enduring, foster, realm, landscape (abstract), crucial, robust, seamless, leverage, navigate (challenges), additionally, furthermore.
- **Spanish:** clave, fundamental, crucial, esencial, integral, robusto, vibrante, intrincado, innovador, transformador, significativo, desafíos, matices, profundizar, potenciar, sinergia, «arrojar luz», «papel crucial», «cada vez más».

In PubMed abstracts, "delves" appeared 28 times more often in 2024 than projected [2]. In one Spanish comparison, «clave» appeared in 51% of AI articles and 4% of human pages; the source is a vendor study, so treat it as indicative [9]. Fixed phrases behave the same way: "serves as a testament" is about 4,000 times more common in AI text than in human text [3]. Preference training appears to amplify such words [6].

## 6. Differences between model families

Across 90,000 AI articles from nine models, 65% of the measured patterns belonged to one model family [4]. Recent GPT models favor correction and hedging ("rather than", "not necessarily"). Claude favors superlatives and importance ("single most", "every single") [4][5]. Gemini favors intensifiers and formal transitions ("incredibly", "furthermore") [4]. Revise for the patterns of the model that drafted the text.

## 7. Not evidence of AI

- Correct grammar, formal prose or plain prose.
- A mixed technical and emotional register, common in neurodivergent writers [1].
- Dictated or assisted writing, once errors are corrected.
- A single em dash. Current models use em dashes less than human writers [4][5]; in Spanish, the raya and «» quotes are correct typography.
- Exclamation marks and parenthetical asides, which humans use more than current models [4].

Removing every dash, colon and parenthesis creates flat punctuation, which is itself a recent model pattern [1].

## 8. Example

Before:
> In today's fast-paced world, our new platform plays a pivotal role. It's not just software; it's a new way of working. The result? Faster closings, happier clients and stronger growth.

Facts the user supplied: since March, quotes are prepared in the new platform instead of spreadsheets.

After:
> Since March we prepare quotes in the new platform instead of spreadsheets.

The draft promised faster closings, happier clients and growth without any evidence. The assistant asks: "How much faster are closings, and compared with what?" It does not invent a figure, and it leaves out the other two claims until the user supports them.

## Optional scanner

`scripts/scan.py` (Python 3, standard library) lists where these patterns appear in .md, .txt, .docx, .html or .pdf files and reports a pattern density per 1,000 words. In a small check run in December 2026, six Spanish news and opinion pieces from 2018 to 2020 and one English essay from 2019 scored between 0 and 17; three model-written drafts in template style scored between 143 and 303. That is a sanity check, not a validation. Read the individual hits instead of chasing a number. A low density does not mean a text is undetectable or human-written.

## Sources

1. Wikipedia: Signs of AI writing (WikiProject AI Cleanup). https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing
2. Kobak et al., Delving into ChatGPT usage in academic writing through excess vocabulary. https://arxiv.org/html/2406.07016v2
3. Pangram, Walking Through AI's Most Overused Phrases. https://www.pangram.com/blog/walking-through-ai-phrases
4. Graphite, AI Tells (September 2026). https://graphite.io/five-percent/research/ai-tells
5. Graphite, AI Tells: Opus 5.5 Update (October 2026). https://graphite.io/five-percent/research/ai-tells-opus-5-5-update
6. Juzek and Ward, Word Overuse and Alignment in Large Language Models. https://arxiv.org/abs/2508.01930
7. Zamaraeva et al., The rise of antithesis in NLP papers. https://arxiv.org/html/2610.10092v1
8. Maldita.es, ¿Se puede saber si un texto está escrito con inteligencia artificial? https://maldita.es/malditatecnologia/20250609/detectar-textos-generados-inteligencia-artificial/
9. Tractomula, Palabras típicas de ChatGPT en español. https://tractomula.com/palabras-que-delatan-a-chatgpt/
