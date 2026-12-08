# Leaderboard

Built by `kemb report` from the files in this folder. Do not edit by hand.

All numbers: FLORES-200 **devtest** (1,012 sentences per language), both search directions averaged. Lines (thresholds) are set on the **dev** split. In brackets: 95% bootstrap interval over sentences. Method: [`docs/METHOD.md`](../docs/METHOD.md).

Reference languages: English, Persian, Arabic, Turkish. "Sorani" means Sorani paired with each of the four reference languages, averaged; the same for Kurmanji and for the control languages.

## 1. Does the right translation rank first?

Accuracy@1 in %, cosine similarity. Sorted by the Sorani column. Size is in millions of parameters. Licence is the tag on the model's Hugging Face page on the day of the run.

| Model | Size (M) | Licence | Reference | Sorani | Kurmanji | Sorani to Kurmanji |
|---|---:|---:|---:|---:|---:|---:|
| [sonar-200](https://huggingface.co/cointegrated/SONAR_200_text_encoder) | 766 | CC BY-NC 4.0 | 99.9 (99.8 to 100.0) | 99.9 (99.7 to 100.0) | 99.6 (99.4 to 99.8) | 99.6 (99.3 to 99.9) |
| [me5-large-instruct](https://huggingface.co/intfloat/multilingual-e5-large-instruct) | 560 | MIT | 100.0 (100.0 to 100.0) | 99.7 (99.5 to 99.9) | 99.8 (99.6 to 99.9) | 99.3 (98.8 to 99.7) |
| [me5-large](https://huggingface.co/intfloat/multilingual-e5-large) | 560 | MIT | 99.9 (99.8 to 100.0) | 94.1 (93.3 to 94.9) | 95.4 (94.7 to 96.1) | 98.9 (98.3 to 99.3) |
| [me5-base](https://huggingface.co/intfloat/multilingual-e5-base) | 278 | MIT | 99.7 (99.6 to 99.8) | 89.6 (88.6 to 90.5) | 89.8 (88.7 to 90.7) | 94.7 (93.5 to 95.9) |
| [me5-small](https://huggingface.co/intfloat/multilingual-e5-small) | 118 | MIT | 98.8 (98.5 to 99.0) | 87.2 (86.0 to 88.3) | 80.1 (78.4 to 81.8) | 85.7 (83.8 to 87.6) |
| [minilm-multilingual](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) | 118 | Apache-2.0 | 98.6 (98.2 to 98.9) | 87.0 (85.4 to 88.4) | 38.6 (36.1 to 41.0) | 28.3 (25.8 to 30.8) |
| [qwen3-0.6b](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | 596 | Apache-2.0 | 99.5 (99.3 to 99.7) | 85.4 (83.7 to 87.1) | 67.1 (64.8 to 69.4) | 56.7 (53.9 to 59.5) |
| [mpnet-multilingual](https://huggingface.co/sentence-transformers/paraphrase-multilingual-mpnet-base-v2) | 278 | Apache-2.0 | 99.2 (98.9 to 99.5) | 84.8 (83.0 to 86.5) | 75.7 (73.5 to 77.7) | 62.4 (59.6 to 65.3) |
| [bge-m3](https://huggingface.co/BAAI/bge-m3) | 568 | MIT | 99.9 (99.8 to 100.0) | 76.3 (74.2 to 78.2) | 98.9 (98.4 to 99.3) | 80.9 (78.7 to 83.1) |
| [labse](https://huggingface.co/sentence-transformers/LaBSE) | 471 | Apache-2.0 | 100.0 (100.0 to 100.0) | 35.5 (32.9 to 38.0) | 99.5 (99.2 to 99.8) | 40.1 (37.4 to 42.9) |
| [arctic-embed-l-v2](https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0) | 568 | Apache-2.0 | 99.4 (99.2 to 99.6) | 30.7 (28.3 to 32.9) | 88.5 (86.9 to 90.1) | 36.4 (33.8 to 38.8) |
| [nomic-v2-moe](https://huggingface.co/nomic-ai/nomic-embed-text-v2-moe) | 475 | Apache-2.0 | 98.4 (98.1 to 98.8) | 16.6 (14.9 to 18.2) | 74.8 (72.9 to 76.8) | 23.9 (21.6 to 26.2) |
| [granite-278m](https://huggingface.co/ibm-granite/granite-embedding-278m-multilingual) | 278 | Apache-2.0 | 95.2 (94.5 to 95.8) | 12.9 (11.4 to 14.5) | 59.8 (57.5 to 62.2) | 14.6 (12.7 to 16.5) |

With margin scoring (ratio margin, k = 4) instead of plain cosine:

| Model | Reference | Sorani | Kurmanji | Sorani to Kurmanji |
|---|---:|---:|---:|---:|
| [sonar-200](https://huggingface.co/cointegrated/SONAR_200_text_encoder) | 100.0 (99.9 to 100.0) | 99.9 (99.8 to 100.0) | 99.9 (99.8 to 100.0) | 99.9 (99.6 to 100.0) |
| [me5-large-instruct](https://huggingface.co/intfloat/multilingual-e5-large-instruct) | 100.0 (100.0 to 100.0) | 100.0 (99.9 to 100.0) | 99.9 (99.8 to 100.0) | 99.8 (99.4 to 100.0) |
| [me5-large](https://huggingface.co/intfloat/multilingual-e5-large) | 100.0 (99.9 to 100.0) | 98.5 (98.0 to 98.9) | 99.3 (99.0 to 99.5) | 99.6 (99.3 to 99.9) |
| [me5-base](https://huggingface.co/intfloat/multilingual-e5-base) | 99.9 (99.9 to 100.0) | 97.0 (96.4 to 97.6) | 97.0 (96.4 to 97.7) | 97.2 (96.2 to 98.1) |
| [me5-small](https://huggingface.co/intfloat/multilingual-e5-small) | 99.8 (99.7 to 99.9) | 95.5 (94.6 to 96.2) | 89.2 (87.8 to 90.7) | 89.3 (87.5 to 91.2) |
| [minilm-multilingual](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) | 99.4 (99.2 to 99.6) | 92.1 (90.8 to 93.3) | 43.5 (40.8 to 46.2) | 32.6 (29.7 to 35.3) |
| [qwen3-0.6b](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | 99.8 (99.7 to 99.9) | 89.5 (88.0 to 91.0) | 71.0 (68.7 to 73.2) | 61.1 (58.1 to 63.8) |
| [mpnet-multilingual](https://huggingface.co/sentence-transformers/paraphrase-multilingual-mpnet-base-v2) | 99.7 (99.5 to 99.9) | 90.3 (88.9 to 91.7) | 81.4 (79.3 to 83.5) | 68.9 (66.1 to 71.6) |
| [bge-m3](https://huggingface.co/BAAI/bge-m3) | 100.0 (99.9 to 100.0) | 83.5 (81.6 to 85.2) | 99.6 (99.3 to 99.8) | 87.1 (85.2 to 89.0) |
| [labse](https://huggingface.co/sentence-transformers/LaBSE) | 100.0 (100.0 to 100.0) | 45.5 (42.7 to 48.1) | 100.0 (99.9 to 100.0) | 48.6 (45.7 to 51.3) |
| [arctic-embed-l-v2](https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0) | 99.8 (99.7 to 99.9) | 38.5 (35.7 to 41.0) | 94.1 (93.0 to 95.2) | 43.6 (40.6 to 46.2) |
| [nomic-v2-moe](https://huggingface.co/nomic-ai/nomic-embed-text-v2-moe) | 99.6 (99.4 to 99.8) | 27.8 (25.5 to 29.9) | 86.1 (84.5 to 87.6) | 36.6 (33.8 to 39.5) |
| [granite-278m](https://huggingface.co/ibm-granite/granite-embedding-278m-multilingual) | 97.7 (97.2 to 98.1) | 15.9 (14.2 to 17.8) | 67.7 (65.5 to 70.0) | 17.6 (15.5 to 19.7) |

![Accuracy by model](figures/accuracy.svg)

## 2. Is it Kurdish, or any low-resource language?

Accuracy@1 in %, cosine, each control language paired with the four reference languages.

| Model | Sorani | Kurmanji | Urdu | Pashto | Uyghur | South Azerbaijani | North Azerbaijani |
|---|---:|---:|---:|---:|---:|---:|---:|
| [sonar-200](https://huggingface.co/cointegrated/SONAR_200_text_encoder) | 99.9 | 99.6 | 99.8 | 99.8 | 99.6 | 94.2 | 99.6 |
| [me5-large-instruct](https://huggingface.co/intfloat/multilingual-e5-large-instruct) | 99.7 | 99.8 | 99.9 | 99.8 | 99.5 | 96.2 | 99.8 |
| [me5-large](https://huggingface.co/intfloat/multilingual-e5-large) | 94.1 | 95.4 | 99.4 | 98.0 | 91.9 | 84.4 | 98.7 |
| [me5-base](https://huggingface.co/intfloat/multilingual-e5-base) | 89.6 | 89.8 | 99.0 | 97.0 | 87.6 | 80.3 | 97.9 |
| [me5-small](https://huggingface.co/intfloat/multilingual-e5-small) | 87.2 | 80.1 | 98.3 | 95.2 | 86.5 | 78.7 | 97.5 |
| [minilm-multilingual](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) | 87.0 | 38.6 | 94.9 | 42.1 | 28.8 | 53.2 | 57.1 |
| [qwen3-0.6b](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | 85.4 | 67.1 | 98.9 | 92.1 | 57.3 | 81.7 | 97.1 |
| [mpnet-multilingual](https://huggingface.co/sentence-transformers/paraphrase-multilingual-mpnet-base-v2) | 84.8 | 75.7 | 97.3 | 85.7 | 81.2 | 57.3 | 96.2 |
| [bge-m3](https://huggingface.co/BAAI/bge-m3) | 76.3 | 98.9 | 99.7 | 99.5 | 99.3 | 85.6 | 99.5 |
| [labse](https://huggingface.co/sentence-transformers/LaBSE) | 35.5 | 99.5 | 99.9 | 99.5 | 99.8 | 80.7 | 99.7 |
| [arctic-embed-l-v2](https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0) | 30.7 | 88.5 | 98.4 | 96.9 | 96.5 | 73.6 | 98.6 |
| [nomic-v2-moe](https://huggingface.co/nomic-ai/nomic-embed-text-v2-moe) | 16.6 | 74.8 | 96.5 | 93.5 | 91.4 | 63.1 | 96.7 |
| [granite-278m](https://huggingface.co/ibm-granite/granite-embedding-278m-multilingual) | 12.9 | 59.8 | 92.3 | 80.0 | 85.9 | 58.7 | 92.1 |

## 3. One line for all languages

A system links two texts when their score is at or above a line. Here the line is set once per model, where the reference languages have equal errors on dev. Each cell: **missed % / false %**. Missed = real translations under the line. False = sentences with a wrong sentence at or above the line.

First, without any line: the median score of real translation pairs. If a model scored all languages alike, the first four columns would be equal. Cosine.

| Model | Reference | Sorani | Kurmanji | Sorani to Kurmanji | Best wrong neighbour, reference |
|---|---:|---:|---:|---:|---:|
| [sonar-200](https://huggingface.co/cointegrated/SONAR_200_text_encoder) | 0.792 | 0.725 | 0.646 | 0.638 | 0.277 |
| [me5-large-instruct](https://huggingface.co/intfloat/multilingual-e5-large-instruct) | 0.950 | 0.915 | 0.920 | 0.926 | 0.845 |
| [me5-large](https://huggingface.co/intfloat/multilingual-e5-large) | 0.905 | 0.854 | 0.865 | 0.943 | 0.826 |
| [me5-base](https://huggingface.co/intfloat/multilingual-e5-base) | 0.896 | 0.850 | 0.854 | 0.927 | 0.826 |
| [me5-small](https://huggingface.co/intfloat/multilingual-e5-small) | 0.900 | 0.864 | 0.865 | 0.927 | 0.846 |
| [minilm-multilingual](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) | 0.860 | 0.713 | 0.432 | 0.453 | 0.544 |
| [qwen3-0.6b](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | 0.821 | 0.683 | 0.631 | 0.627 | 0.561 |
| [mpnet-multilingual](https://huggingface.co/sentence-transformers/paraphrase-multilingual-mpnet-base-v2) | 0.897 | 0.723 | 0.690 | 0.652 | 0.584 |
| [bge-m3](https://huggingface.co/BAAI/bge-m3) | 0.832 | 0.591 | 0.754 | 0.632 | 0.583 |
| [labse](https://huggingface.co/sentence-transformers/LaBSE) | 0.872 | 0.224 | 0.809 | 0.289 | 0.511 |
| [arctic-embed-l-v2](https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0) | 0.726 | 0.268 | 0.584 | 0.403 | 0.469 |
| [nomic-v2-moe](https://huggingface.co/nomic-ai/nomic-embed-text-v2-moe) | 0.739 | 0.439 | 0.599 | 0.549 | 0.585 |
| [granite-278m](https://huggingface.co/ibm-granite/granite-embedding-278m-multilingual) | 0.824 | 0.618 | 0.733 | 0.682 | 0.719 |

Now with the line. Plain cosine:

| Model | Line | Reference | Sorani | Kurmanji | Sorani to Kurmanji |
|---|---:|---:|---:|---:|---:|
| [sonar-200](https://huggingface.co/cointegrated/SONAR_200_text_encoder) | 0.464 | 2.3 / 1.1 | 2.7 / 1.2 | 12.5 / 0.6 | 10.5 / 1.4 |
| [me5-large-instruct](https://huggingface.co/intfloat/multilingual-e5-large-instruct) | 0.903 | 0.9 / 0.2 | 28.8 / 0.0 | 23.9 / 0.1 | 12.5 / 0.3 |
| [me5-large](https://huggingface.co/intfloat/multilingual-e5-large) | 0.868 | 5.8 / 2.6 | 72.0 / 6.2 | 60.0 / 7.8 | 0.3 / 92.2 |
| [me5-base](https://huggingface.co/intfloat/multilingual-e5-base) | 0.861 | 7.4 / 3.9 | 69.3 / 9.8 | 63.0 / 10.1 | 0.1 / 97.3 |
| [me5-small](https://huggingface.co/intfloat/multilingual-e5-small) | 0.870 | 9.1 / 6.7 | 64.2 / 13.4 | 59.2 / 15.5 | 0.6 / 99.1 |
| [minilm-multilingual](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) | 0.703 | 9.9 / 8.6 | 47.2 / 4.3 | 90.1 / 1.3 | 92.2 / 3.8 |
| [qwen3-0.6b](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | 0.678 | 4.8 / 2.3 | 47.4 / 1.7 | 61.9 / 2.1 | 63.7 / 5.1 |
| [mpnet-multilingual](https://huggingface.co/sentence-transformers/paraphrase-multilingual-mpnet-base-v2) | 0.753 | 7.9 / 6.0 | 59.0 / 2.5 | 67.1 / 2.5 | 77.9 / 3.8 |
| [bge-m3](https://huggingface.co/BAAI/bge-m3) | 0.708 | 5.0 / 2.4 | 93.4 / 0.0 | 28.0 / 0.8 | 86.2 / 0.0 |
| [labse](https://huggingface.co/sentence-transformers/LaBSE) | 0.702 | 1.1 / 0.8 | 99.3 / 0.0 | 16.1 / 0.3 | 99.1 / 0.0 |
| [arctic-embed-l-v2](https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0) | 0.601 | 13.6 / 6.6 | 98.9 / 0.2 | 55.1 / 2.6 | 97.6 / 0.6 |
| [nomic-v2-moe](https://huggingface.co/nomic-ai/nomic-embed-text-v2-moe) | 0.665 | 17.9 / 9.3 | 99.5 / 0.2 | 76.7 / 1.8 | 96.2 / 3.8 |
| [granite-278m](https://huggingface.co/ibm-granite/granite-embedding-278m-multilingual) | 0.768 | 16.4 / 13.0 | 97.4 / 1.0 | 65.8 / 7.9 | 93.8 / 6.6 |

Margin score:

| Model | Line | Reference | Sorani | Kurmanji | Sorani to Kurmanji |
|---|---:|---:|---:|---:|---:|
| [sonar-200](https://huggingface.co/cointegrated/SONAR_200_text_encoder) | 1.197 | 0.1 / 0.0 | 0.2 / 0.1 | 0.7 / 0.0 | 0.9 / 0.1 |
| [me5-large-instruct](https://huggingface.co/intfloat/multilingual-e5-large-instruct) | 1.036 | 0.1 / 0.0 | 5.8 / 0.0 | 6.2 / 0.0 | 17.4 / 0.0 |
| [me5-large](https://huggingface.co/intfloat/multilingual-e5-large) | 1.026 | 0.5 / 0.3 | 18.1 / 0.1 | 16.4 / 0.2 | 10.9 / 0.0 |
| [me5-base](https://huggingface.co/intfloat/multilingual-e5-base) | 1.019 | 0.9 / 0.6 | 21.9 / 0.1 | 21.1 / 0.4 | 16.2 / 0.1 |
| [me5-small](https://huggingface.co/intfloat/multilingual-e5-small) | 1.012 | 1.7 / 1.4 | 18.1 / 1.1 | 29.0 / 1.3 | 25.3 / 1.4 |
| [minilm-multilingual](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) | 1.137 | 2.4 / 1.9 | 21.2 / 1.6 | 70.7 / 3.9 | 83.9 / 3.2 |
| [qwen3-0.6b](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | 1.086 | 1.0 / 0.5 | 24.8 / 1.1 | 43.0 / 2.3 | 54.7 / 2.0 |
| [mpnet-multilingual](https://huggingface.co/sentence-transformers/paraphrase-multilingual-mpnet-base-v2) | 1.143 | 1.8 / 1.5 | 28.4 / 1.3 | 38.1 / 2.1 | 60.8 / 1.1 |
| [bge-m3](https://huggingface.co/BAAI/bge-m3) | 1.111 | 0.5 / 0.2 | 54.6 / 0.1 | 5.7 / 0.1 | 52.0 / 0.0 |
| [labse](https://huggingface.co/sentence-transformers/LaBSE) | 1.156 | 0.0 / 0.0 | 74.8 / 1.4 | 0.8 / 0.0 | 71.2 / 2.2 |
| [arctic-embed-l-v2](https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0) | 1.148 | 1.8 / 1.2 | 82.1 / 2.0 | 21.4 / 1.6 | 86.2 / 0.5 |
| [nomic-v2-moe](https://huggingface.co/nomic-ai/nomic-embed-text-v2-moe) | 1.058 | 2.5 / 1.9 | 93.2 / 0.8 | 37.3 / 1.9 | 91.1 / 0.1 |
| [granite-278m](https://huggingface.co/ibm-granite/granite-embedding-278m-multilingual) | 1.027 | 5.6 / 4.2 | 92.1 / 4.0 | 47.4 / 6.4 | 92.8 / 2.8 |

## 4. A line of its own for each language pair

The line is set per language pair on dev (equal errors), then measured on devtest. Each cell: **missed % / false %**. This is the best a per-language line can do.

| Model | Sorani, cosine | Sorani, margin | Kurmanji, cosine | Kurmanji, margin |
|---|---:|---:|---:|---:|
| [sonar-200](https://huggingface.co/cointegrated/SONAR_200_text_encoder) | 1.9 / 1.8 | 0.1 / 0.3 | 6.1 / 3.6 | 0.4 / 0.3 |
| [me5-large-instruct](https://huggingface.co/intfloat/multilingual-e5-large-instruct) | 3.5 / 2.3 | 0.7 / 0.8 | 4.3 / 3.1 | 1.1 / 0.4 |
| [me5-large](https://huggingface.co/intfloat/multilingual-e5-large) | 18.0 / 11.8 | 3.4 / 3.5 | 16.4 / 11.5 | 3.7 / 3.1 |
| [me5-base](https://huggingface.co/intfloat/multilingual-e5-base) | 24.8 / 20.5 | 6.8 / 5.7 | 23.3 / 19.6 | 6.6 / 5.5 |
| [me5-small](https://huggingface.co/intfloat/multilingual-e5-small) | 26.1 / 20.7 | 8.7 / 6.7 | 29.4 / 28.6 | 14.9 / 13.3 |
| [minilm-multilingual](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) | 24.8 / 21.3 | 12.3 / 9.2 | 58.7 / 54.5 | 53.9 / 53.8 |
| [qwen3-0.6b](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | 20.4 / 21.0 | 12.4 / 12.2 | 36.5 / 33.8 | 29.5 / 28.2 |
| [mpnet-multilingual](https://huggingface.co/sentence-transformers/paraphrase-multilingual-mpnet-base-v2) | 27.0 / 23.9 | 13.9 / 11.6 | 31.9 / 29.5 | 21.2 / 20.3 |
| [bge-m3](https://huggingface.co/BAAI/bge-m3) | 34.9 / 25.8 | 19.6 / 18.6 | 9.3 / 6.1 | 1.7 / 1.1 |
| [labse](https://huggingface.co/sentence-transformers/LaBSE) | 59.2 / 62.5 | 51.8 / 53.4 | 6.5 / 3.2 | 0.5 / 0.0 |
| [arctic-embed-l-v2](https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0) | 63.3 / 61.8 | 57.0 / 63.0 | 24.3 / 20.7 | 10.3 / 9.3 |
| [nomic-v2-moe](https://huggingface.co/nomic-ai/nomic-embed-text-v2-moe) | 70.9 / 68.4 | 63.8 / 69.0 | 36.2 / 31.3 | 19.0 / 18.5 |
| [granite-278m](https://huggingface.co/ibm-granite/granite-embedding-278m-multilingual) | 76.5 / 78.1 | 77.0 / 79.4 | 42.7 / 42.0 | 33.5 / 33.0 |

## 5. Sorani spelling

The same Sorani sentences with one letter typed the non-standard way. Accuracy@1 in %, cosine, Sorani against English, Persian, Arabic, Turkish and Kurmanji. "All three" = Arabic kaf, Arabic yeh and heh + non-joiner together.

How common each variant is in real web text (FineWeb-2 ckb_Arab (train), 554,993 pages): Arabic kaf is 29% of all kaf letters and the majority form on 25% of pages. Arabic yeh is 1.1% of yeh letters. Heh is 40% of heh + ae letters (8% in FLORES, where heh only writes the consonant h) and outnumbers ae on 33% of pages. The corpus holds almost no non-joiners (167 in total), so it cannot show whether those pages were typed with heh + non-joiner or with bare heh.

| Model | Standard | Arabic kaf | Arabic yeh | Heh for e | Heh + non-joiner for e | All three |
|---|---:|---:|---:|---:|---:|---:|
| [sonar-200](https://huggingface.co/cointegrated/SONAR_200_text_encoder) | 99.8 (99.6 to 99.9) | 99.8 | 99.6 | 99.4 | 99.6 | 99.4 |
| [me5-large-instruct](https://huggingface.co/intfloat/multilingual-e5-large-instruct) | 99.6 (99.4 to 99.8) | 99.6 | 99.4 | 99.0 | 98.8 | 98.1 |
| [me5-large](https://huggingface.co/intfloat/multilingual-e5-large) | 95.1 (94.4 to 95.8) | 94.4 | 93.5 | 90.6 | 89.9 | 87.8 |
| [me5-base](https://huggingface.co/intfloat/multilingual-e5-base) | 90.7 (89.8 to 91.5) | 89.4 | 85.9 | 83.2 | 83.0 | 77.1 |
| [me5-small](https://huggingface.co/intfloat/multilingual-e5-small) | 87.0 (85.9 to 88.0) | 85.3 | 77.8 | 80.1 | 78.8 | 66.4 |
| [minilm-multilingual](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) | 75.4 (73.9 to 76.6) | 72.3 | 67.2 | 64.7 | 64.1 | 50.8 |
| [qwen3-0.6b](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | 79.7 (78.1 to 81.5) | 78.8 | 74.3 | 69.4 | 70.3 | 62.9 |
| [mpnet-multilingual](https://huggingface.co/sentence-transformers/paraphrase-multilingual-mpnet-base-v2) | 80.3 (78.7 to 82.0) | 77.1 | 73.9 | 69.0 | 66.2 | 56.6 |
| [bge-m3](https://huggingface.co/BAAI/bge-m3) | 77.2 (75.2 to 79.1) | 74.6 | 73.2 | 69.4 | 66.0 | 61.6 |
| [labse](https://huggingface.co/sentence-transformers/LaBSE) | 36.6 (34.0 to 39.0) | 34.7 | 33.2 | 39.9 | 39.9 | 37.4 |
| [arctic-embed-l-v2](https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0) | 31.8 (29.5 to 34.0) | 28.8 | 27.9 | 26.4 | 25.2 | 22.8 |
| [nomic-v2-moe](https://huggingface.co/nomic-ai/nomic-embed-text-v2-moe) | 18.3 (16.5 to 19.9) | 16.8 | 16.3 | 17.0 | 15.5 | 14.6 |
| [granite-278m](https://huggingface.co/ibm-granite/granite-embedding-278m-multilingual) | 13.3 (11.9 to 14.9) | 12.1 | 12.0 | 12.9 | 11.7 | 10.7 |

Points lost against the standard spelling:

| Model | Arabic kaf | Arabic yeh | Heh for e | Heh + non-joiner for e | All three |
|---|---:|---:|---:|---:|---:|
| [sonar-200](https://huggingface.co/cointegrated/SONAR_200_text_encoder) | 0.0 | 0.2 | 0.4 | 0.2 | 0.4 |
| [me5-large-instruct](https://huggingface.co/intfloat/multilingual-e5-large-instruct) | 0.0 | 0.2 | 0.7 | 0.8 | 1.5 |
| [me5-large](https://huggingface.co/intfloat/multilingual-e5-large) | 0.8 | 1.6 | 4.5 | 5.2 | 7.3 |
| [me5-base](https://huggingface.co/intfloat/multilingual-e5-base) | 1.3 | 4.8 | 7.5 | 7.6 | 13.6 |
| [me5-small](https://huggingface.co/intfloat/multilingual-e5-small) | 1.7 | 9.2 | 6.9 | 8.2 | 20.6 |
| [minilm-multilingual](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) | 3.1 | 8.1 | 10.7 | 11.3 | 24.6 |
| [qwen3-0.6b](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | 0.9 | 5.5 | 10.3 | 9.5 | 16.8 |
| [mpnet-multilingual](https://huggingface.co/sentence-transformers/paraphrase-multilingual-mpnet-base-v2) | 3.2 | 6.4 | 11.4 | 14.2 | 23.8 |
| [bge-m3](https://huggingface.co/BAAI/bge-m3) | 2.6 | 4.0 | 7.7 | 11.1 | 15.6 |
| [labse](https://huggingface.co/sentence-transformers/LaBSE) | 1.9 | 3.3 | -3.3 | -3.3 | -0.8 |
| [arctic-embed-l-v2](https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0) | 3.0 | 3.9 | 5.4 | 6.6 | 9.0 |
| [nomic-v2-moe](https://huggingface.co/nomic-ai/nomic-embed-text-v2-moe) | 1.4 | 2.0 | 1.2 | 2.8 | 3.6 |
| [granite-278m](https://huggingface.co/ibm-granite/granite-embedding-278m-multilingual) | 1.2 | 1.3 | 0.4 | 1.6 | 2.7 |

![Spelling](figures/spelling.svg)

## 6. How the tokenizer cuts each language

Characters per token on devtest (higher = the tokenizer knows longer pieces of the language).

| Model | English | Persian | Arabic | Turkish | Kurmanji | Sorani | Sorani, all three spelling variants |
|---|---:|---:|---:|---:|---:|---:|---:|
| [sonar-200](https://huggingface.co/cointegrated/SONAR_200_text_encoder) | 4.31 | 3.58 | 2.73 | 3.89 | 2.96 | 3.22 | 2.77 |
| [me5-large-instruct](https://huggingface.co/intfloat/multilingual-e5-large-instruct) | 4.30 | 3.68 | 3.23 | 4.26 | 3.09 | 1.83 | 2.16 |
| [me5-large](https://huggingface.co/intfloat/multilingual-e5-large) | 4.30 | 3.68 | 3.23 | 4.26 | 3.09 | 1.83 | 2.16 |
| [me5-base](https://huggingface.co/intfloat/multilingual-e5-base) | 4.30 | 3.68 | 3.23 | 4.26 | 3.09 | 1.83 | 2.16 |
| [me5-small](https://huggingface.co/intfloat/multilingual-e5-small) | 4.30 | 3.68 | 3.23 | 4.26 | 3.09 | 1.83 | 2.16 |
| [minilm-multilingual](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) | 4.30 | 3.68 | 3.23 | 4.26 | 3.09 | 1.83 | 2.16 |
| [qwen3-0.6b](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | 4.78 | 1.74 | 2.59 | 3.03 | 2.18 | 1.35 | 1.50 |
| [mpnet-multilingual](https://huggingface.co/sentence-transformers/paraphrase-multilingual-mpnet-base-v2) | 4.30 | 3.68 | 3.23 | 4.26 | 3.09 | 1.83 | 2.16 |
| [bge-m3](https://huggingface.co/BAAI/bge-m3) | 4.30 | 3.68 | 3.23 | 4.26 | 3.09 | 1.83 | 2.16 |
| [labse](https://huggingface.co/sentence-transformers/LaBSE) | 4.85 | 3.95 | 3.50 | 4.58 | 3.49 | 2.19 | 2.81 |
| [arctic-embed-l-v2](https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0) | 4.30 | 3.68 | 3.23 | 4.26 | 3.09 | 1.83 | 2.16 |
| [nomic-v2-moe](https://huggingface.co/nomic-ai/nomic-embed-text-v2-moe) | 4.30 | 3.68 | 3.23 | 4.26 | 3.09 | 1.83 | 2.16 |
| [granite-278m](https://huggingface.co/ibm-granite/granite-embedding-278m-multilingual) | 4.30 | 3.68 | 3.23 | 4.26 | 3.09 | 1.83 | 2.16 |

## 7. Same model, another setting

The main tables use the setting the model card recommends for symmetric tasks. Some models score differently with another prefix. Accuracy@1 in %, cosine. Checked against MTEB's published numbers in [`docs/VALIDATION.md`](../docs/VALIDATION.md).

| Model | Prefix | Reference | Sorani | Kurmanji |
|---|---:|---:|---:|---:|
| [me5-large](https://huggingface.co/intfloat/multilingual-e5-large) | 'query: ' | 99.9 (99.8 to 100.0) | 94.1 (93.3 to 94.9) | 95.4 (94.7 to 96.1) |
| [me5-large-noprefix](https://huggingface.co/intfloat/multilingual-e5-large) | '' | 99.9 (99.9 to 100.0) | 97.7 (97.2 to 98.3) | 98.7 (98.3 to 99.1) |
| [me5-base](https://huggingface.co/intfloat/multilingual-e5-base) | 'query: ' | 99.7 (99.6 to 99.8) | 89.6 (88.6 to 90.5) | 89.8 (88.7 to 90.7) |
| [me5-base-noprefix](https://huggingface.co/intfloat/multilingual-e5-base) | '' | 99.6 (99.4 to 99.7) | 94.2 (93.3 to 95.1) | 95.1 (94.3 to 95.9) |
| [me5-small](https://huggingface.co/intfloat/multilingual-e5-small) | 'query: ' | 98.8 (98.5 to 99.0) | 87.2 (86.0 to 88.3) | 80.1 (78.4 to 81.8) |
| [me5-small-noprefix](https://huggingface.co/intfloat/multilingual-e5-small) | '' | 98.4 (98.0 to 98.8) | 88.1 (87.0 to 89.3) | 81.0 (79.1 to 82.6) |
