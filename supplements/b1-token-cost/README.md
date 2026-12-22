# Sinhala token cost in 23 tokenizers (measurement B1)

Supplement B1 to [*Sinhala Language Support in Large Language Models*](../../paper/sinhala-llm-landscape.md), version 0.1.1 · 19 December 2026; SinhalaLM added in version 0.1.3, NanoLlama 250M, SinhalaLLM 1.7B and six more community tokenizers in version 1.0 · 22 December 2026  \
Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Corrections: [GitHub issues](https://github.com/kasunben/sinhala-llm-landscape/issues).

## Summary

For the same content, Sinhala text needs between 1.2 and 12.7 times more tokens than English text. The value changes with the tokenizer.

We measured 23 tokenizers on two sets of Sinhala text. These are the main results:

- Of the general models, Gemma 3 and Gemma 4 have the lowest cost: 2.3 Sinhala tokens for each English token.
- SinLlama, a tokenizer with added Sinhala tokens, has a cost of only 1.2.
- The Mistral tokenizer has no Sinhala tokens. It cuts each Sinhala letter into 3 bytes. Its cost is 12.4. The Nemotron tokenizer gives the same result.
- No tokenizer of a general model damages Sinhala text. Each of them that can decode gives back the exact text, with each zero-width joiner.
- SinhalaLM, a small model trained only for Sinhala, has a tokenizer that removes each zero-width joiner. Its vocabulary has no token for this character. Thus, after decoding, words such as ශ්‍රී are incorrect.
- NanoLlama 250M, a small model trained only for Sinhala, has the lowest Sinhala cost of all: 1.37 tokens for each Sinhala word on FLORES+. It keeps each zero-width joiner. SinhalaLLM 1.7B, with Sinhala tokens added to SmolLM2, needs 1.55, almost the same as SinLlama.
- Four older Sinhala GPT-2 tokenizers need approximately 4.2 tokens for each Sinhala word, although each has 14,000 to 48,000 Sinhala tokens. The GPT-2 rule that divides the text before tokenization makes a division before each Sinhala vowel sign. Thus, no token can contain a vowel sign in the middle of a word.

Our values agree with a published paper for the three tokenizers that it measured.

This report uses ASD Simplified Technical English (STE).

## Problem

A language model does not read words. It reads small units of text, called tokens. A tokenizer cuts the text into tokens. Each model has its own tokenizer.

If a tokenizer cuts Sinhala into many small tokens, these problems occur:

- Each request costs more, because services charge for each token.
- The model can hold less Sinhala text in its context window.
- The model writes Sinhala text more slowly, because it writes one token at a time.
- During training, the model sees less Sinhala text in each step.

Many Sinhala letter clusters use an invisible character, the zero-width joiner (ZWJ). If a tokenizer removes this character, the text becomes incorrect.

Before this measurement, only one paper gave Sinhala token counts ([Darshana, 2026](https://arxiv.org/abs/2603.25309)). That paper measured three tokenizers. We found no published values for Gemma, Qwen, Mistral or Nemotron. The paper *Sinhala Language Support in Large Language Models*, version 0.1 ([repository](https://github.com/kasunben/sinhala-llm-landscape)), shows this gap in Section 4.1.

## Method

### Text

We used two sets of text.

| Set | Source | Sentences | Sinhala words | Zero-width joiners |
| --- | --- | --- | --- | --- |
| Wikipedia | Sinhala Wikipedia (snapshot 2023-11-01), training split only, 2,000 sentences selected with seed 20261219 | 2,000 | 31,214 | 2,473 |
| FLORES+ | FLORES+ devtest, Sinhala (`sin_Sinh`) and English (`eng_Latn`), the same sentences in the two languages | 1,012 | 20,708 | 1,370 |

The Wikipedia sample does not use the validation or test split. These splits stay sealed for later model tests. All text is in Unicode normalization form NFC.

### Tokenizers

We measured 23 tokenizers with four tools:

- **GGUF vocabulary:** the vocabulary inside the GGUF model files of six models that we run locally, read with `llama-tokenize`. This tool counts tokens only. It cannot decode them. For NanoLlama 250M and NanoGPT 98M (added on 22 December 2026), the tokenizer is only in the GGUF file. Thus, we also decoded their tokens with the `/detokenize` function of the llama.cpp server.
- **Hugging Face `tokenizer.json`:** read with the `tokenizers` library (version 1.0.0).
- **OpenAI encodings:** read with the `tiktoken` library (version 0.14.0).
- **Word BPE (own copy):** for SinhalaLM only (added on 22 December 2026). Its `tokenizer.json` does not load: 6,462 of its merge rules make tokens that are not in its vocabulary. The model card says that the correct tokenizer is the `FastBPETokenizer` code, with the file `bpe_vocabulary.json`. We read this code and wrote the same procedure in our script. We did not run the code of SinhalaLM. The procedure divides the text at spaces, and divides each word into Unicode characters and an end mark. Then it applies the merge rules in their order of priority. A character that is not in the vocabulary becomes the token `<UNK>`.

We downloaded only the tokenizer files, not the model weights, except for NanoLlama 250M and NanoGPT 98M (their GGUF files of 488 MB and 197 MB hold the tokenizers). Each file agrees with the size or the hash that Hugging Face publishes for it.

### Counts

For each tokenizer, we recorded these values:

1. The number of tokens.
2. The number of tokens for each word. A word is the text between two spaces.
3. The number of characters for each token.
4. On FLORES+: the number of Sinhala tokens, divided by the number of English tokens for the same sentences.
5. If the decoded text is the same as the original text.
6. If each zero-width joiner stays in the decoded text.

We joined the sentences with one space. We did not add special tokens, such as a start token.

Value 4 is the most important value. It compares each tokenizer with itself on the same content. Thus, it does not depend on how we count Sinhala words.

## Results

### Sinhala against English

![Sinhala needs 1.2 to 12.7 times the English tokens for the same text](figures/sinhala-english-token-ratio.png)

*Measured 2026-12-19 and 2026-12-22 with scripts/03-token-cost.py · FLORES+ devtest, 1,012 Sinhala and English sentences · 19 tokenizers (SinhalaLM, NanoLlama 250M, NanoGPT 98M and `flax-community/Sinhala-gpt2` are not in the figure; see below)*

The best tokenizer needs 1.2 Sinhala tokens for each English token. The worst needs 12.7. Of the general models, Gemma has the lowest cost (2.28).

SinhalaLM is not in the figure. Its ratio is 0.72: it needs fewer tokens for Sinhala (54,757) than for English (76,389). This does not show a low Sinhala cost. It shows a high English cost, because its vocabulary was made from Sinhala text. English needs 3.49 tokens for each word in SinhalaLM, but approximately 1.23 in the other tokenizers. Thus, the ratio does not compare SinhalaLM with the other tokenizers. Compare its Sinhala tokens for each word in the table below.

NanoLlama 250M is also not in the figure, for the same reason: its ratio is 0.45, because English needs 2.86 tokens for each word in its vocabulary. SinhalaLLM 1.7B (added on 22 December 2026) has the lowest ratio of all: 1.16.

NanoGPT 98M (0.55) and `flax-community/Sinhala-gpt2` (0.65) are not in the figure, for the same reason: English needs approximately 2.6 and 6.0 tokens for each word in their vocabularies. The other four Sinhala GPT-2 and GPT-Neo tokenizers, added on 22 December 2026, are in the figure.

### Tokens for each word and decoding

The two text sets give the same order. The values on FLORES+ are 2% to 7% lower than on Wikipedia. All counts are also in [`results/`](results/) as CSV.

| Tokenizer | Tool | Tokens for each word, Wikipedia | Tokens for each word, FLORES+ | Text and ZWJ unchanged after decoding |
| --- | --- | --- | --- | --- |
| SinLlama (Llama 3 with Sinhala tokens added) | tokenizer.json | 1.66 | 1.54 | Yes |
| Gemma 4 (12B, 26B A4B) | GGUF | 3.18 | 2.98 | Not examined |
| Gemma 3 | tokenizer.json | 3.18 | 2.98 | Yes |
| OpenAI o200k | tiktoken | 3.62 | 3.49 | Yes |
| Phi-4-mini | tokenizer.json | 3.62 | 3.49 | Yes |
| Llama 4 Scout | tokenizer.json | 3.71 | 3.52 | Yes |
| Inkling 2 Mini | GGUF | 4.00 | 3.86 | Not examined |
| Qwen4 35B A3B, Qwen3.8 Flash Next | GGUF | 5.12 | 4.93 | Not examined |
| DeepSeek V3 | tokenizer.json | 6.13 | 5.98 | Yes |
| Qwen3 | tokenizer.json | 9.47 | 9.26 | Yes |
| Llama 3.1 | tokenizer.json | 11.63 | 11.37 | Yes |
| OpenAI cl100k (GPT-4) | tiktoken | 11.71 | 11.44 | Yes |
| Ministral 3 8B (Mistral Tekken) | tokenizer.json | 16.99 | 16.60 | Yes |
| Nemotron 3.5 Super | GGUF | 16.99 | 16.60 | Not examined |
| SinhalaLM (added 2026-12-22) | word BPE (own copy) | 2.79 | 2.64 | **No**: each ZWJ is removed |
| NanoLlama 250M (added 2026-12-22) | GGUF, decoded with the llama.cpp server | 1.45 | 1.37 | Yes (one space is added at the start) |
| SinhalaLLM 1.7B (added 2026-12-22) | tokenizer.json | 1.66 | 1.55 | Yes |
| NanoGPT 98M (added 2026-12-22) | GGUF, decoded with the llama.cpp server | 1.62 | 1.52 | Yes (one space is added at the start) |
| `keshan/sinhala-gpt2` (added 2026-12-22) | tokenizer.json | 4.26 | 4.13 | Yes |
| `yasas/gpt2-sinhala-large` (added 2026-12-22) | tokenizer.json | 4.26 | 4.13 | ZWJ yes; two Wikipedia lines with Greek and Korean text changed |
| `flax-community/Sinhala-gpt2` (added 2026-12-22) | tokenizer.json | 4.27 | 4.14 | Yes |
| `Ransaka/sinhala-gpt2` (added 2026-12-22) | tokenizer.json | 4.44 | 4.27 | Yes |
| `Suchinthana/sinhala-gpt-neo` (added 2026-12-22) | tokenizer.json | 16.97 | 16.57 | Yes |

## Findings

### 1. Sinhala costs more than English in all tokenizers

Each tokenizer needs more tokens for Sinhala than for English. The difference is 1.2 times for the best tokenizer and 12.7 times for the worst.

### 2. Gemma has the lowest cost of the general models

Gemma 3 and Gemma 4 need 2.3 Sinhala tokens for each English token. The two models give the same count, to the token. Thus, they almost certainly use the same vocabulary.

### 3. Added Sinhala tokens almost remove the extra cost

SinLlama is the Llama 3 tokenizer with added Sinhala tokens. Llama 3.1 needs 8.7 Sinhala tokens for each English token. SinLlama needs 1.2. The added tokens decrease the cost by approximately 7 times.

### 4. Mistral has no Sinhala tokens

The Mistral tokenizer (Tekken, 131,072 entries) has no token for a full Sinhala letter. We examined each of its 530,344 tokens on the Wikipedia sample. No token contains a full Sinhala character. Thus, the tokenizer cuts each Sinhala letter into its 3 UTF-8 bytes. The Nemotron tokenizer gives the same count, to the token.

### 5. New tokenizers cost less than old tokenizers

On FLORES+:

- OpenAI o200k needs 3.2 times fewer tokens than the older cl100k.
- Llama 4 Scout needs 3.2 times fewer tokens than Llama 3.1.
- Qwen4 needs 1.9 times fewer tokens than Qwen3.

The Qwen3 vocabulary has a high cost (7.0), but the Qwen3 web page names Sinhala as a supported language.

### 6. No tokenizer of a general model damages Sinhala text

*This finding was "No tokenizer damages Sinhala text" in version 0.1.1, for the first 14 tokenizers. Finding 7 shows the exception.*

Ten of the first 14 tokenizers can decode. For each of them, the decoded text is the same as the original text. Each zero-width joiner stays in the text. The four GGUF vocabularies were not examined, because `llama-tokenize` cannot decode. Gemma 3 has the same vocabulary as Gemma 4, so this result is probably also correct for Gemma 4.

Thus, the ZWJ errors in other reports do not come from these tokenizers. One cause in other reports is the NLLB normaliser, which removes the ZWJ.

### 7. The SinhalaLM tokenizer removes each zero-width joiner

SinhalaLM ([LankaAI/SinhalaLM-V.0.0.1](https://huggingface.co/LankaAI/SinhalaLM-V.0.0.1)) is a model of 33 million parameters, trained only for Sinhala. Its vocabulary has 15,000 tokens. We added it on 22 December 2026.

- **Its cost is low.** On FLORES+, it needs 2.64 tokens for each Sinhala word. Only SinLlama (1.54) needs fewer. Gemma needs 2.98. SinhalaLM needs 11% fewer Sinhala tokens than Gemma (54,757 and 61,736), with a vocabulary that is much smaller.
- **It removes each zero-width joiner.** Its vocabulary has no token for the ZWJ (U+200D) or the zero-width non-joiner (U+200C). Each of these characters becomes `<UNK>`, and decoding removes `<UNK>`. Thus, all 2,473 joiners in the Wikipedia sample and all 1,370 in FLORES+ are lost. For example, ශ්‍රී becomes the tokens ශ්, `<UNK>`, ර and ී.
- **Some punctuation is also lost.** Curved quotation marks and some dashes are not in the vocabulary. In all, 3.2% of the tokens on Wikipedia and 2.6% on FLORES+ are `<UNK>`. Most of them are joiners.
- **Its `tokenizer.json` is broken.** Standard tools cannot load it. Other persons must use the code of the model to tokenize text correctly.

A model that never sees the ZWJ cannot write it. Thus, SinhalaLM probably cannot write words such as ශ්‍රී correctly. We did not run the model to examine this.

### 8. Two community tokenizers made for Sinhala have the lowest cost

We added two small models from Hugging Face on 22 December 2026. Each has its own Sinhala tokenizer.

- **NanoLlama 250M** ([rasikarsw/Sinhala-NanoLlama-250M-Instruct-GGUF](https://huggingface.co/rasikarsw/Sinhala-NanoLlama-250M-Instruct-GGUF)) was trained only for Sinhala, with a vocabulary of 32,000 tokens. On FLORES+, it needs 1.37 tokens for each Sinhala word. This is 11% fewer than SinLlama (1.54) and 54% fewer than Gemma (2.98). Its model card gives approximately 1.15 tokens for each word. On our texts, the value is 19% to 26% higher. It keeps each zero-width joiner and each zero-width non-joiner. The word ශ්‍රී is one token. English needs 2.86 tokens for each word.
- **SinhalaLLM 1.7B** ([namindu94/SinhalaLLM-1.7B](https://huggingface.co/namindu94/SinhalaLLM-1.7B)) adds 14,192 Sinhala tokens to the tokenizer of SmolLM2. It needs 1.55 tokens for each Sinhala word, almost the same as SinLlama, and English stays at 1.26.

These tokenizers show that a low Sinhala cost is possible with the joiners kept. The low cost does not show that the models are good: in Supplement B2, both models are at the random level on Sinhala questions.

A third model, `Captainsl/SinhalaLLM`, has the same tokenizer as SinLlama (see Validation). Thus, it is not a new tokenizer.

### 9. Older Sinhala GPT-2 tokenizers divide each word at its vowel signs

We added five older Sinhala models of the GPT-2 and GPT-Neo types on 22 December 2026: [`flax-community/Sinhala-gpt2`](https://huggingface.co/flax-community/Sinhala-gpt2), [`keshan/sinhala-gpt2`](https://huggingface.co/keshan/sinhala-gpt2), [`Ransaka/sinhala-gpt2`](https://huggingface.co/Ransaka/sinhala-gpt2), [`yasas/gpt2-sinhala-large`](https://huggingface.co/yasas/gpt2-sinhala-large) and [`Suchinthana/sinhala-gpt-neo`](https://huggingface.co/Suchinthana/sinhala-gpt-neo). We also added NanoGPT 98M ([rasikarsw/Sinhala-NanoGPT-98M-Instruct-GGUF](https://huggingface.co/rasikarsw/Sinhala-NanoGPT-98M-Instruct-GGUF)), the earlier version of NanoLlama 250M.

- **Four have many Sinhala tokens, but a high cost.** The flax, keshan, Ransaka and yasas vocabularies have 14,000 to 48,000 Sinhala tokens. But each needs approximately 4.2 tokens for each Sinhala word on FLORES+, more than Gemma (2.98).
- **The cause is the GPT-2 rule that divides the text before tokenization.** This rule keeps letters together, but Unicode does not classify the Sinhala vowel signs and the virama (්) as letters. Thus, the rule divides the text before each sign, and no token can contain a sign in the middle of a word. For example, සඳහා becomes ` සඳහ` and `ා`, and ලංකාවේ becomes 5 tokens. The four tokenizers divide our test phrase into the same 16 tokens. The largest vocabulary (yasas, 144,047 entries) does not help. We examined this on one phrase, and the token counts agree with it.
- **The joiners stay.** Each of these tokenizers keeps each zero-width joiner. But ශ්‍රී becomes 4 or 5 tokens.
- **`Suchinthana/sinhala-gpt-neo` has no Sinhala tokens.** It uses the English GPT-Neo tokenizer without changes. It needs 16.57 tokens for each Sinhala word, the highest value in this report.
- **NanoGPT 98M is close to NanoLlama 250M.** It needs 1.52 tokens for each Sinhala word, and keeps each joiner. The word ශ්‍රී is one token.

Four more repositories have a `tokenizer.json` that is the same file as one of these, by its Hugging Face file id: [`keshan/sinhala-gpt2-newswire`](https://huggingface.co/keshan/sinhala-gpt2-newswire) (the same as flax), [`Ransaka/sinhala-gpt-lyrics`](https://huggingface.co/Ransaka/sinhala-gpt-lyrics), and the two other [`Suchinthana`](https://huggingface.co/Suchinthana) GPT-Neo models (`-cc100`, `-siwiki`). We did not measure them again.

## Validation

Four checks show that the method is correct.

### Comparison with a published paper

[Darshana (2026)](https://arxiv.org/abs/2603.25309) measured three of our tokenizers on a different Sinhala corpus of 30 million sentences. Our values are 7% to 10% higher, in the same order.

| Tokenizer | Tokens for each word (our Wikipedia sample) | Tokens for each word (Darshana, 2026) | Our value ÷ their value |
| --- | --- | --- | --- |
| OpenAI o200k | 3.62 | 3.324 | 1.09 |
| Llama 4 Scout | 3.71 | 3.476 | 1.07 |
| DeepSeek V3 | 6.13 | 5.581 | 1.10 |

The difference is almost constant. A different corpus and a different method of counting words can cause a constant difference. An error in one tokenizer cannot cause it.

### Agreement of the two text sets

All 14 tokenizers are in the same order on the two text sets. On FLORES+, the tokens for each word are 3% to 7% lower than on Wikipedia. SinhalaLM, added later, agrees: 5% lower on FLORES+. NanoLlama 250M and SinhalaLLM 1.7B also agree: 6% and 7% lower. The six tokenizers added after them are 2% to 6% lower, in the same order.

### Own copy of the SinhalaLM procedure

We removed each character that is not in the SinhalaLM vocabulary from the three texts (Wikipedia, FLORES+ Sinhala and English). Then each text gave back the exact text after decoding, and each token was in the vocabulary. This shows that our copy makes only tokens of the vocabulary. It does not show that it is the same as the original code in every detail. We did not run the original code. The SinLlama counts, measured again in the same run, were the same as on 19 December 2026.

### Equal counts for equal vocabularies

Three pairs gave the same count, to the token, on the two text sets:

- Gemma 3 and Gemma 4.
- OpenAI o200k and Phi-4-mini. These two counts come from two different tools (`tiktoken` and `tokenizers`).
- Mistral (Ministral 3 8B) and Nemotron 3.5 Super.

`Captainsl/SinhalaLLM` gave the same counts as SinLlama. Its vocabulary is the same as the SinLlama vocabulary, entry by entry. For SinhalaLLM 1.7B, the GGUF file and the `tokenizer.json` gave the same counts.

### English baseline

English needs approximately 1.23 tokens for each word in Gemma (27,046 tokens for 21,901 words). Other reports give approximately 1.3.

## Limits

The models and tokenizers that we left out, and the reasons, are in [DECISIONS.md](../DECISIONS.md).

- **Formal text only.** Wikipedia and FLORES+ are formal, written text. FLORES+ is a professional translation from English. Informal text, social media text and code-mixed text can give different results.
- **Cost, not quality.** A low token count does not show that a model writes good Sinhala. It shows only the cost.
- **Words are approximate.** We count a word as the text between two spaces. This is only an approximation for Sinhala. The Sinhala ÷ English ratio does not use word counts.
- **No decoding for GGUF vocabularies.** We did not examine the decoded text for Gemma 4, Inkling 2 Mini, Qwen4 and Nemotron. For NanoLlama 250M and NanoGPT 98M, the llama.cpp server decoded the text.
- **One cause, one phrase.** We found the cause of the high cost of the Sinhala GPT-2 tokenizers on one phrase. The counts agree with it, but we did not examine each word.
- **yasas: two lines changed.** In `yasas/gpt2-sinhala-large`, a Greek letter and some Korean text came back as replacement characters, because some byte tokens are not in its vocabulary. The Sinhala text came back correctly.
- **Closed models are not included.** We did not measure Claude or Gemini. Their token counts are available only through paid services with keys. We did not measure Kimi, because its tokenizer needs code from its repository.
- **SinhalaLM: our own copy of its procedure.** We wrote the procedure again from its code, and did not run the original. The counts include each `<UNK>` token. Each unknown character also divides its word into more tokens. SinhalaLM was trained on a Sinhala text set that possibly contains Wikipedia text. If it does, the Wikipedia result is too good for SinhalaLM. The FLORES+ result is a better comparison.
- **One tokenizer for each family.** For Mistral, we measured the tokenizer of Ministral 3 8B only. Other Mistral models can use different tokenizers.

## Data, code and AI assistance

### Code

The script `03-token-cost.py` does all steps: it selects the sample, pairs the FLORES+ sentences and counts the tokens. It uses only the Python standard library, and `tokenizers` and `tiktoken` for those tools. Its option `--word-bpe` has our own copy of the SinhalaLM procedure. It has a self-test. The script is in this repository: [`scripts/03-token-cost.py`](../../scripts/03-token-cost.py).

### Data

We do not publish the text samples or the tokenizer files. Their licences and gate terms do not permit it, or we did not read them for that use. The file [`results/files.sha256`](results/files.sha256) gives the SHA-256 hash of the Wikipedia sample (`3b2c562a…483d`) and of each tokenizer file. Thus, other persons can find the same files.

All measurements ran on 2026-12-19 on one CPU, with no GPU, except the tokenizers added later (2026-12-22). Each run took less than one minute.

The SinhalaLM licence permits research and non-commercial evaluation, and does not permit redistribution of the tokenizer. We publish only counts.

### AI assistance

Claude (Anthropic) wrote the script, ran the measurements and wrote this report, under the direction of the author. The author accepted the gate terms and downloaded the gated files. The author approved each SinhalaLM download, and the downloads of the community models. The author downloaded the gated `yasas` tokenizer. A person did not examine each count. The checks in the Validation section were done by script.

### References

- Kusal Darshana. 2026. [Separate Before You Compress: The WWHO Tokenization Architecture](https://arxiv.org/abs/2603.25309). arXiv:2603.25309.
- FLORES+ (Open Language Data Initiative). [openlanguagedata/flores\_plus](https://huggingface.co/datasets/openlanguagedata/flores_plus), devtest split.
- Wikimedia. [Sinhala Wikipedia dataset](https://huggingface.co/datasets/wikimedia/wikipedia), snapshot 2023-11-01.
- Kasun Benthara. 2026. [Sinhala Language Support in Large Language Models: status, resources and gaps, December 2026](https://github.com/kasunben/sinhala-llm-landscape). Version 0.1.
- Tokenizers: [Gemma 3](https://huggingface.co/google/gemma-3-27b-it), [Llama 3.1](https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct), [Llama 4 Scout](https://huggingface.co/meta-llama/Llama-4-Scout-17B-16E-Instruct), [Qwen3](https://huggingface.co/Qwen/Qwen3-8B), [DeepSeek V3](https://huggingface.co/deepseek-ai/DeepSeek-V3), [Phi-4-mini](https://huggingface.co/microsoft/Phi-4-mini-instruct), [Ministral 3 8B](https://huggingface.co/mistralai/Ministral-3-8B-Instruct-2512), [SinLlama](https://huggingface.co/polyglots/SinLlama_v01), [SinhalaLM](https://huggingface.co/LankaAI/SinhalaLM-V.0.0.1) (tokenizer code from [SinhalaLM-V.0.0.1-it](https://huggingface.co/LankaAI/SinhalaLM-V.0.0.1-it)), [NanoLlama 250M](https://huggingface.co/rasikarsw/Sinhala-NanoLlama-250M-Instruct-GGUF), [SinhalaLLM 1.7B](https://huggingface.co/namindu94/SinhalaLLM-1.7B), [`Captainsl/SinhalaLLM`](https://huggingface.co/Captainsl/SinhalaLLM), [NanoGPT 98M](https://huggingface.co/rasikarsw/Sinhala-NanoGPT-98M-Instruct-GGUF), the Sinhala GPT-2 and GPT-Neo models named in Finding 9, [tiktoken](https://github.com/openai/tiktoken).
