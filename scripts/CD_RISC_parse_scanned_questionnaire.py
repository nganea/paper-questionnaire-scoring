# CD_RISC_parse_questionnaire.py

import os
import glob
import cv2
import numpy as np
import pandas as pd
import shutil
from pdf2image import convert_from_path

# Labels and scoring values for CD-RISC
COLUMNS = [
    (0, "Not true at all"),
    (1, "Rarely true"),
    (2, "Sometimes true"),
    (3, "Often true"),
    (4, "True nearly all the time")
]

# Manually defined grid positions for each box: 10 questions x 5 columns
pageX = 1455  # horizontal position in page
pageY = 1210  # vertical position in page
FIXED_BOXES = [
    [(pageX + 170 * i, pageY + 83 * q, 50, 50) for i in range(5)] for q in range(10)
]

def make_output_paths(pdf_path):
    base = os.path.splitext(pdf_path)[0]
    output_dir = base
    os.makedirs(output_dir, exist_ok=True)
    per_q_file = os.path.join(output_dir, f"{os.path.basename(base)}_parsed_answers_perQ.csv")
    summary_file = os.path.join(output_dir, f"{os.path.basename(base)}_parsed_answers.csv")
    return output_dir, per_q_file, summary_file

def pdf_to_images(pdf_path, dpi=300):
    return convert_from_path(pdf_path, dpi=dpi)

def preprocess_image(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    eq = cv2.equalizeHist(gray)
    blur = cv2.GaussianBlur(eq, (5, 5), 0)
    return blur

def analyze_fixed_layout(img, fixed_boxes):
    results = []
    column_scores = {value: 0 for value, _ in COLUMNS}

    for idx, row in enumerate(fixed_boxes):
        marked_col = None
        max_darkness = 0
        for i, (x, y, w, h) in enumerate(row):
            roi = img[y:y+h, x:x+w]
            roi_gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY) if len(roi.shape) == 3 else roi
            _, roi_thresh = cv2.threshold(roi_gray, 180, 255, cv2.THRESH_BINARY_INV)
            non_zero = cv2.countNonZero(roi_thresh)
            darkness = non_zero / (w * h)
            if darkness > max_darkness and darkness > 0.035:
                max_darkness = darkness
                marked_col = i

        if marked_col is not None:
            value, label = COLUMNS[marked_col]
            results.append({"question": idx + 1, "value": value, "label": label})
            column_scores[value] += 1

    return results, column_scores

def draw_fixed_boxes(image, fixed_boxes, results):
    for i, row in enumerate(fixed_boxes):
        for j, (x, y, w, h) in enumerate(row):
            selected = next((r['value'] for r in results if r['question'] == i + 1), None)
            color = (0, 255, 0) if selected == j else (0, 0, 255)
            cv2.rectangle(image, (x, y), (x + w, y + h), color, 5)
            cv2.putText(image, str(j), (x + 2, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
    return image

def compute_total_score(column_scores):
    return sum(value * count for value, count in column_scores.items())

def process_pdf(pdf_path):
    images = pdf_to_images(pdf_path)
    all_results = []
    final_scores = None

    base = os.path.splitext(os.path.basename(pdf_path))[0]

    for i, img in enumerate(images):
        img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        processed = preprocess_image(img_cv)
        results, column_scores = analyze_fixed_layout(processed, FIXED_BOXES)

        debug_img = draw_fixed_boxes(img_cv.copy(), FIXED_BOXES, results)
        output_dir, _, _ = make_output_paths(pdf_path)
        debug_filename = f"{base}_debug.png"
        cv2.imwrite(os.path.join(output_dir, debug_filename), debug_img)

        all_results.extend(results)
        final_scores = column_scores

    return all_results, final_scores

def save_results(per_q_file, summary_file, results, scores):
    df = pd.DataFrame(results)
    total = compute_total_score(scores)
    score_df = pd.DataFrame([{"Scale": "CD_RISC", "Total Score": total}])

    df.to_csv(per_q_file, index=False)
    score_df.to_csv(summary_file, index=False)

if __name__ == '__main__':
    pattern = "*_CD_RISC.pdf"
    pdf_files = glob.glob(pattern)

    for input_pdf in pdf_files:
        answers, score_summary = process_pdf(input_pdf)
        output_dir, per_q_file, summary_file = make_output_paths(input_pdf)
        save_results(per_q_file, summary_file, answers, score_summary)
        shutil.copy(input_pdf, os.path.join(output_dir, os.path.basename(input_pdf)))
        print(f"✅ Processed {input_pdf} → saved in {output_dir}/")
