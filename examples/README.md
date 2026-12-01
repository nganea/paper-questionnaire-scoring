# Try the CD-RISC-10 parser with a synthetic scan

This demo uses original prompts about everyday planning and fictional marks placed where the parser expects to find answer boxes. The actual questionnaire forms and scans that reproduce them are omitted from this public repository because of copyright and permission restrictions. Obtain the official forms from their rights holders. The demo checks response extraction only. Its total has no interpretation as a resilience score.

1. Follow the [software setup](../README.md#software-and-dependencies).
2. Download [Demo_CD_RISC.pdf](Demo_CD_RISC.pdf) and [CD_RISC_parse_scanned_questionnaire.py](../scripts/CD_RISC_parse_scanned_questionnaire.py) into the same working folder. Keep the PDF filename as shown.
3. Open a terminal in that folder and run:

   ```sh
   python CD_RISC_parse_scanned_questionnaire.py
   ```

4. Open the generated `Demo_CD_RISC/` folder. Compare the results with these reference files:

   - [Item CSV](Demo_CD_RISC_parsed_answers_perQ.csv) contains ten values in order, **0, 1, 2, 3, 4, 4, 3, 2, 1, 0**. The label column uses the real parser's labels.
   - [Summary CSV](Demo_CD_RISC_parsed_answers.csv) reports a total of **20**.
   - [Debug image](Demo_CD_RISC_debug.png) shows the detected choices in green and the other boxes in red.

The demonstration PDF is ready to run without masking or aligning it.
