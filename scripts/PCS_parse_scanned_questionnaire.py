# PCS_parse_questionnaire.py

import os
import re
import cv2
import glob
import shutil
import pytesseract
from pdf2image import convert_from_path
import numpy as np
import pandas as pd

# Define answer regexes for fuzzy matching
ANSWER_REGEX = {
    "MILDLY": r"M[I1]LD[L1]Y",
    "MODERATELY": r"MODERATELY",
    "SEVERELY": r"SEVERELY",
    "EXTREMELY": r"EXTREMELY"
}

PHRASE_TARGETS = {
    "NOT AT ALL": ["NOT", "AT", "ALL"]
}

ANSWER_SCORES = {
    "NOT AT ALL": 0,
    "MILDLY": 1,
    "MODERATELY": 2,
    "SEVERELY": 3,
    "EXTREMELY": 4
}

SUBSCALES = {
    "Rumination": [8, 9, 10, 11],
    "Magnification": [6, 7, 13],
    "Helplessness": [1, 2, 3, 4, 5, 12],
    "Catastrophisation": list(range(1, 14))
}

if os.environ.get("TESSERACT_CMD"):
    pytesseract.pytesseract.tesseract_cmd = os.environ["TESSERACT_CMD"]

def make_output_paths(pdf_path):
    base = os.path.splitext(pdf_path)[0]
    output_dir = base
    os.makedirs(output_dir, exist_ok=True)
    per_q_file = os.path.join(output_dir, f"{os.path.basename(base)}_parsed_answers_perQ.csv")
    summary_file = os.path.join(output_dir, f"{os.path.basename(base)}_parsed_answers.csv")
    return output_dir, per_q_file, summary_file

def pdf_to_images(pdf_path, dpi=300):
    return convert_from_path(pdf_path, dpi=dpi)

def dynamic_line_group(df, y_buffer=10):
    df = df.sort_values('top').copy()
    line_id = 0
    current_line_y = None
    line_ids = []

    for _, row in df.iterrows():
        y_center = row['top'] + row['height'] / 2
        if current_line_y is None or abs(y_center - current_line_y) > y_buffer:
            line_id += 1
            current_line_y = y_center
        line_ids.append(line_id)

    df['line_id'] = line_ids
    return df

def extract_text_and_boxes(image):
    data = pytesseract.image_to_data(image, lang='eng', config='--psm 6', output_type=pytesseract.Output.DATAFRAME)
    data = data.dropna(subset=['text'])
    data['text'] = data['text'].str.upper().str.strip()
    data['text'] = data['text'].apply(lambda t: re.sub(r'[^A-Z]', '', t))

    matched = []
    for label, regex in ANSWER_REGEX.items():
        rows = data[data['text'].str.contains(regex, regex=True, na=False)].copy()
        rows['text'] = label
        matched.append(rows)

    for label, sequence in PHRASE_TARGETS.items():
        candidates = []
        for i in range(len(data) - 2):
            row1, row2, row3 = data.iloc[i], data.iloc[i + 1], data.iloc[i + 2]
            if (
                row1['text'] == sequence[0] and
                row2['text'] == sequence[1] and
                row3['text'] == sequence[2] and
                abs(row1['top'] - row2['top']) < 10 and
                abs(row2['top'] - row3['top']) < 10 and
                row1['left'] < row2['left'] < row3['left']
            ):
                new_row = row1.copy()
                new_row['text'] = label
                candidates.append(new_row)
        if candidates:
            phrase_df = pd.DataFrame(candidates)
            matched.append(phrase_df)

    if matched:
        answer_boxes = pd.concat(matched)
        answer_boxes = dynamic_line_group(answer_boxes)
    else:
        answer_boxes = pd.DataFrame(columns=['text', 'left', 'top', 'width', 'height', 'line_id'])

    return answer_boxes

def infer_missing_answers(answer_boxes):
    expected_answers = set(ANSWER_SCORES.keys())
    answer_table = []
    for idx, (line_id, group) in enumerate(answer_boxes.groupby('line_id')):
        found_answers = set(group['text'])
        missing = list(expected_answers - found_answers)
        answer_table.append({
            'question': idx + 1,
            'found': sorted(found_answers),
            'missing': missing[0] if len(missing) == 1 else None,
            'score': ANSWER_SCORES.get(missing[0], None) if len(missing) == 1 else None
        })
    return answer_table

def draw_detected_boxes(image, boxes_df):
    for _, row in boxes_df.iterrows():
        x, y, w, h = int(row['left']), int(row['top']), int(row['width']), int(row['height'])
        color = (0, 0, 255)
        cv2.rectangle(image, (x, y), (x + w, y + h), color, 2)
        cv2.putText(image, row['text'], (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
    return image

def process_pdf(pdf_path, debug_image_path):
    images = pdf_to_images(pdf_path)
    all_results = []

    for i, img in enumerate(images):
        open_cv_img = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        answer_boxes = extract_text_and_boxes(open_cv_img)
        table = infer_missing_answers(answer_boxes)

        debug_img = draw_detected_boxes(open_cv_img.copy(), answer_boxes)
        cv2.imwrite(debug_image_path, debug_img)

        all_results.extend(table)

    return all_results

def save_results(per_q_file, summary_file, results):
    df = pd.DataFrame(results, columns=['question', 'found', 'missing', 'score'])
    df_per_q = df[['question', 'score']].copy()
    for subscale, items in SUBSCALES.items():
        df[subscale + '_Score'] = df.apply(lambda row: row['score'] if row['question'] in items else 0, axis=1)
    summary = {
        'scale': [],
        'score': []
    }
    for scale in SUBSCALES:
        summary['scale'].append(scale)
        summary['score'].append(df[scale + '_Score'].sum())
    df_summary = pd.DataFrame(summary)
    df_summary.to_csv(summary_file, index=False)
    df_per_q.to_csv(per_q_file, index=False)

if __name__ == '__main__':
    pattern = "*_PCS.pdf"
    pdf_files = glob.glob(pattern)

    for input_pdf in pdf_files:
        output_dir, per_q_file, summary_file = make_output_paths(input_pdf)
        debug_image_path = os.path.join(output_dir, f"{os.path.basename(output_dir)}_debug.png")

        shutil.copy2(input_pdf, output_dir)

        results = process_pdf(input_pdf, debug_image_path)
        save_results(per_q_file, summary_file, results)
        print(f"✅ Processed {input_pdf}")
