# Try the parsers with synthetic scans

This demo uses original prompts about everyday planning and fictional marks placed where the parser expects to find answer boxes. The actual questionnaire forms and scans that reproduce them are omitted from this public repository because of copyright and permission restrictions. Obtain the official forms from their rights holders. These examples check how the parsers extract and code responses. The resulting scores have no clinical meaning.

Browse by questionnaire: [CD-RISC-10](CD-RISC-10/), [PCS-C](PCS-C/), [PedsQL](PedsQL/), [S-LANSS](S-LANSS/), or [STAI](STAI/).

## CD-RISC-10

1. Follow the [software setup](../README.md#software-and-dependencies).
2. Download [Demo_CD_RISC.pdf](CD-RISC-10/Demo_CD_RISC.pdf) and [CD_RISC_parse_scanned_questionnaire.py](../scripts/CD_RISC_parse_scanned_questionnaire.py) into the same working folder. Keep the PDF filename as shown.
3. Open a terminal in that folder and run:

   ```sh
   python CD_RISC_parse_scanned_questionnaire.py
   ```

4. Open the generated `Demo_CD_RISC/` folder. Compare the results with these reference files:

   - [Item CSV](CD-RISC-10/Demo_CD_RISC_parsed_answers_perQ.csv) contains ten values in order, **0, 1, 2, 3, 4, 4, 3, 2, 1, 0**. The label column uses the real parser's labels.
   - [Summary CSV](CD-RISC-10/Demo_CD_RISC_parsed_answers.csv) reports a total of **20**.
   - [Debug image](CD-RISC-10/Demo_CD_RISC_debug.png) shows the detected choices in green and the other boxes in red.

The demonstration PDF is ready to run without masking or aligning it.

## More examples

Follow the [software setup](../README.md#software-and-dependencies). For each row below, download the PDF and its script into the same folder, then run `python` followed by the script filename from that folder. Keep the PDF name as shown. Each parser writes its results into a subfolder named after the PDF.

| Example input | Script | Expected output |
| --- | --- | --- |
| [PCS-C PDF](PCS-C/Demo_PCS.pdf) | [PCS script](../scripts/PCS_parse_scanned_questionnaire.py) | [Item CSV](PCS-C/Demo_PCS_parsed_answers_perQ.csv), [summary CSV](PCS-C/Demo_PCS_parsed_answers.csv), [debug image](PCS-C/Demo_PCS_debug.png) |
| [PedsQL child-layout PDF](PedsQL/Demo_C_PedsQL.pdf) | [PedsQL script](../scripts/PedsQL_parse_scanned_questionnaire.py) | [Item CSV](PedsQL/Demo_C_PedsQL_parsed_answers_perQ.csv), [summary CSV](PedsQL/Demo_C_PedsQL_parsed_answers.csv), [example debug image](PedsQL/Demo_C_PedsQL_1_Physical_debug.png). All seven section images are in the [PedsQL folder](PedsQL/). |
| [S-LANSS PDF](S-LANSS/Demo_S-LANSS.pdf) | [S-LANSS script](../scripts/S-LANSS_parse_scanned_questionnaire.py) | [Item CSV](S-LANSS/Demo_S-LANSS_parsed_answers_perQ.csv), [summary CSV](S-LANSS/Demo_S-LANSS_parsed_answers.csv), [debug image](S-LANSS/Demo_S-LANSS_debug.png) |
| [STAI PDF](STAI/Demo_STAI.pdf) | [STAI script](../scripts/STAI_parse_scanned_questionnaire.py) | [Item CSV](STAI/Demo_STAI_parsed_answers_perQ.csv), [summary CSV](STAI/Demo_STAI_parsed_summary.csv), [State debug image](STAI/Demo_STAI_debug_page_State.png), [Trait debug image](STAI/Demo_STAI_debug_page_Trait.png) |

### How to read the coding

- **PCS-C.** The PDF already has the selected labels masked in white. The red boxes show the labels Tesseract read. The missing label determines the item score. Item 1 has the first label masked and scores **0**. The expected total is **23**.
- **PedsQL.** The green circles show the detected raw answers. The parser reverses raw options 0–4 onto the 100–0 scale in steps of 25. Item 1 is coded **0 → 100** and item 5 is coded **4 → 0**. The example covers both Generic Core and Multidimensional Fatigue. Their expected totals are **53.26** and **48.61**, respectively, rounded to two decimals.
- **S-LANSS.** The green box shows the selected option. In the CSV, `Raw` is the option position (**1** or **2**) and `Score` is the item-specific weight. Item 2 selects option **2** and scores **5**. The expected total is **12**.
- **STAI.** The green circles show the detected raw answers. On reverse-keyed items the parser records `5 − raw`. Item 1 is coded **1 → 4**, and item 3 keeps its raw value of **3**. The expected State and Trait totals are **46** and **53**.
