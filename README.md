# Paper questionnaire scoring

Python scripts for extracting item responses and calculating scores from scanned paper questionnaires. Each script processes one questionnaire type. Review the extracted responses against the original scans before using the scores.

Try the [synthetic examples](examples/) to run any of the five parsers on a demo PDF and compare your output with the expected item CSV, summary CSV and debug images. The actual questionnaire forms and scans that reproduce them are omitted from this public repository because of copyright and permission restrictions.

## Quick start

1. Install the software below. Download or clone this repository.
2. Copy the Python script you need from [scripts/](scripts/) into the folder containing the **working copies** of your questionnaire PDFs. Keep that folder outside the public repository.
3. Prepare and rename the PDFs as shown below. Open a terminal in that same folder and activate your Python environment.
4. Run the corresponding script. It processes every PDF with the matching filename in the **current working directory**, without searching subfolders.

| Questionnaire | Example PDF filename | Command |
| --- | --- | --- |
| [PCS-C](#pcs-c) | `Example_PCS.pdf` | `python PCS_parse_scanned_questionnaire.py` |
| [CD-RISC-10](#cd-risc-10) | `Example_CD_RISC.pdf` | `python CD_RISC_parse_scanned_questionnaire.py` |
| [PedsQL](#pedsql) | `Example_C_PedsQL.pdf` (self-report) or `Example_P_PedsQL.pdf` (parent proxy) | `python PedsQL_parse_scanned_questionnaire.py` |
| [S-LANSS](#s-lanss) | `Example_S-LANSS.pdf` | `python S-LANSS_parse_scanned_questionnaire.py` |
| [STAI Form Y](#stai-form-y) | `Example_STAI.pdf` | `python STAI_parse_scanned_questionnaire.py` |

If the terminal prints nothing, check your current directory, the filename suffix and the lowercase `.pdf` extension. In Spyder, set the working directory to the PDF folder before running the script.

## Software and dependencies

- **Python.** Python 3.12 was used for the sample runs. Install NumPy, pandas, OpenCV, pdf2image and pytesseract using either setup below. Spyder is optional.
- **Poppler** is required by every script to render the PDFs at 300 dpi. Confirm that `pdftoppm -v` runs from the same terminal.
- **Tesseract OCR** with English language data is required for PCS-C. Confirm that `tesseract --version` and `tesseract --list-langs` work. If Tesseract is installed outside PATH, set `TESSERACT_CMD` to the executable path. [Tesseract installation guide](https://tesseract-ocr.github.io/tessdoc/Installation.html)

For Anaconda Prompt or another Conda terminal:

```sh
conda create -n questionnaire-scoring -c conda-forge python=3.12 numpy pandas opencv pdf2image pytesseract poppler tesseract
conda activate questionnaire-scoring
```

If using pip, install Poppler and Tesseract separately and make their executables available on PATH. Then run this from the repository folder in your chosen Python environment:

```sh
python -m pip install -r requirements.txt
```

Example for a separate Tesseract installation in Windows Command Prompt:

```bat
set "TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe"
```

## Prepare scans

Keep the original PDFs and edit a copy. Use upright, straight, full-page scans with consistent margins and page size. Preserve page geometry when applying an opaque white mask and verify that the edit appears in the rendered PDF. The coordinate-based scripts assume the form layout and the position of each answer cell at 300 dpi. Check a sample overlay before processing a batch. If the grid is shifted, use a correctly aligned scan or calibrate the coordinates for your layout.

| Script | What to prepare |
| --- | --- |
| **PCS-C** | Use one scored page. On each answered row, cover the **selected, circled response text** with an opaque white mark. Keep the four other choices readable. OCR infers the response when exactly one label is missing. On a blank row leave all choices visible. Review unclear or multiple responses manually. |
| **CD-RISC-10, PedsQL, S-LANSS and STAI** | Where a respondent clearly crossed out a mistake, mask the **crossed-out mark** and leave the final response visible. Keep masks within the relevant answer area and preserve adjacent grid lines. These scripts use darkness to choose responses, so heavy crossed-out marks and marks in neighbouring cells can be selected. |
| **PedsQL** | Put the Generic Core page first and the Fatigue page second. The supplied example is the UK English teen self-report layout (ages 13–18). Validate any proxy or alternative layout against its overlay. |
| **S-LANSS** | Use just the page with the seven scored items as the first PDF page. On this layout, the parser samples the right-hand printed score choices. Check manually if the respondent marked only the response text. |
| **STAI Form Y** | Put Y-1 (State, items 1–20) first and Y-2 (Trait, items 21–40) second. |
| **CD-RISC-10** | Use a single page with the 10-item response grid. |

For blanks or unclear marks, record missingness or resolve the response under your study protocol. The scripts can generate a plausible-looking number for an incomplete scan.

## Outputs and review

Each PDF gets its own folder named after the PDF stem. It contains a copy of the input PDF, a `*_parsed_answers_perQ.csv` with item-level results, a summary CSV, and diagnostic PNG images. The summary is `*_parsed_answers.csv` except for STAI, which uses `*_parsed_summary.csv`. Reruns can overwrite outputs, so keep reviewed data separately.

- Open the original PDF, the diagnostic PNGs and the item CSV. Check that the boxes or grid align and compare each response to the original. Green boxes or circles show the detector's selection on the darkness-based scripts. PCS-C red boxes show the labels that OCR **read**.
- Confirm the expected row counts and order (PCS-C 13, CD-RISC-10 10, Generic Core 23 plus Fatigue 18, S-LANSS 7, STAI 20 per form). Check for blanks, faint or crossed-out marks, shifted rows and incorrect selections. A complete row count alone cannot establish accuracy.
- After correcting responses in a separate reviewed dataset, recompute summaries using the instrument's rules. Keep scans, diagnostic images and participant-level CSVs in approved local or study storage. Obtain questionnaire forms and manuals from the relevant rights holders.

## Check your results

Try the [synthetic examples](examples/) to see how each script reads and codes responses. Before processing a batch of your own scans, check the debug overlays and compare the extracted answers with the original forms. For scripts that use fixed answer positions, make sure the boxes or grid lines line up with the scan. After correcting any responses, recalculate the scores from the reviewed item values. The PedsQL parent proxy layout has not yet been verified on a sample scan.

## PCS-C

The **Pain Catastrophizing Scale for Children** measures pain-related rumination, magnification and helplessness. Sum the 13 responses scored 0–4 for a total of **0–52**. Higher scores indicate more pain-related catastrophic thinking. The CSV reports rumination (items 8–11, 0–16), magnification (6, 7, 13, 0–12), helplessness (1–5, 12, 0–24) and the total labelled `Catastrophisation`. [Crombez et al., 2003](https://pubmed.ncbi.nlm.nih.gov/12927636/)

Proposed reference bands in a paediatric chronic-pain sample are **0–14 low, 15–25 moderate and 26–52 high**. Apply them in the context of that population. [Pielech et al., 2014](https://pubmed.ncbi.nlm.nih.gov/25180013/)

OCR groups labels by line and numbers the lines in order. If a whole line goes undetected, later numbers can shift. Scores can be blank when zero or multiple labels are missing and the summary can still sum partial data. Verify all 13 rows before interpreting the total.

## CD-RISC-10

The **10-item Connor–Davidson Resilience Scale** measures self-reported resilience. Sum the ten 0–4 responses for **0–40**, with higher scores indicating greater resilience. The manual gives US adult general-population reference quartiles of **0–29, 30–32, 33–36 and 37–40**. These are descriptive norms. For adolescent samples, use suitable age- and population-specific data where available. [Campbell-Sills & Stein, 2007](https://pubmed.ncbi.nlm.nih.gov/18157881/)

The item CSV reports question, value and label. If no option exceeds the darkness threshold, the row is omitted, and the script still sums the detected values. Check the grid and all ten items before accepting the total.

## PedsQL

**PedsQL 4.0 Generic Core Scales** measure health-related quality of life across physical (8 items), emotional (5), social (5) and school (5) functioning. The **Multidimensional Fatigue Scale** measures general, sleep/rest and cognitive fatigue (6 items each). Both reverse-transform raw scores `0, 1, 2, 3, 4` to `100, 75, 50, 25, 0`. Higher Generic Core scores mean better quality of life. Higher Fatigue scores mean fewer fatigue problems. [Official scoring instructions](https://www.pedsql.org/score.html) · [Varni et al., 2001](https://pubmed.ncbi.nlm.nih.gov/11468499/)

Average the transformed responses within each scale. For the Generic Core and Fatigue totals, average the respective 23 or 18 items on a complete form. With missing answers, average answered items for eligible scores and withhold a score where more than half its items are missing. The optional Psychosocial Health Summary combines the 15 emotional, social and school items and can be calculated from the reviewed item file. [PedsQL scoring manual](https://pedsql.org/PedsQL-Scoring.pdf)

Commonly cited **Generic Core total** at-risk reference points are **69.7 for child self-report** and **65.4 for parent proxy-report** (one SD below their respective population means). Fatigue interpretation should use a comparable age group and reporter. A threshold of 70 would be a study-specific choice for Fatigue. [Varni et al., 2003](https://pubmed.ncbi.nlm.nih.gov/14616041/) · [Upton et al., 2005](https://pubmed.ncbi.nlm.nih.gov/15804349/)

The script exports raw and transformed responses, seven section means and two totals. It chooses the darkest cell in every row, including rows left blank. Recompute missing-data scores from reviewed items. Check that the Generic Core total uses items 1–23 only and the Fatigue total uses 24–41 only.

## S-LANSS

The **Self-report Leeds Assessment of Neuropathic Symptoms and Signs** screens for features of predominantly neuropathic pain. The first option scores 0 and the second option is weighted **5, 5, 3, 2, 1, 5 and 3** for items 1–7. Sum the weights for **0–24**. Higher scores indicate more neuropathic features. **12 or higher** is the original adult screening threshold. Interpret it as a screening result and verify applicability to the population studied. [Bennett et al., 2005](https://pubmed.ncbi.nlm.nih.gov/15772908/)

The item CSV records selected option as `Raw` (1 or 2) and its weighted `Score`. The script picks one option per row even when no response was marked. Check all seven selections.

## STAI Form Y

The **State–Trait Anxiety Inventory (STAI Form Y)** measures how anxious someone feels right now (State Anxiety, Y-1) and how anxious they tend to feel in general (Trait Anxiety, Y-2). Each response is recorded as selected on a scale from 1 to 4. Reverse-score the designated items by turning 1 into 4, 2 into 3, 3 into 2, and 4 into 1. For **State Anxiety** (Y-1, items 1–20), reverse items **1, 2, 5, 8, 10, 11, 15, 16, 19 and 20**. For **Trait Anxiety** (Y-2, items 21–40), reverse items **21, 23, 26, 27, 30, 33, 34, 36 and 39**. Add the 20 scored responses for each form separately. Each total ranges from **20 to 80**, with higher scores indicating greater anxiety. [Spielberger et al., 1983](https://www.apa.org/pi/about/publications/caregivers/practice-settings/assessment/tools/trait-state.html) · [Seok et al., 2018](https://www.mdpi.com/2071-1050/10/9/3311) · [Yang et al., 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6383064/)

Adult screening studies commonly use cut-off scores of **40 for State Anxiety** and **44 for Trait Anxiety**. Scores at or above the relevant cut-off are flagged as elevated in those studies. These thresholds have limited specificity and should be interpreted with population-appropriate norms. They do not establish adolescent cut-offs. [Dümmler et al., 2025](https://pubmed.ncbi.nlm.nih.gov/41416518/)

Check both pages against the item CSV (`raw` and `scored`). The parser picks a cell even for a blank item. This version includes items **23 and 34** in the Form Y Trait reverse key. If you used the earlier script, recompute Trait totals from reviewed raw responses.

## Development

I developed these scripts with assistance from OpenAI’s GPT-4o. I used GPT‑6 to help prepare this repository, document the scoring workflows and create the synthetic examples.

## Licence

The scripts, documentation and synthetic examples in this repository are available under the [MIT License](LICENSE). The original questionnaire forms are subject to their respective rights holders’ terms.
