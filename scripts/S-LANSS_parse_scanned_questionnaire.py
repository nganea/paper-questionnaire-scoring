# S-LANSS_parse_questionnaire.py

import os
import cv2
import glob
import shutil
import numpy as np
import pandas as pd
from pdf2image import convert_from_path

SCORES = {
    1: [0, 5],
    2: [0, 5],
    3: [0, 3],
    4: [0, 2],
    5: [0, 1],
    6: [0, 5],
    7: [0, 3],
}

# Common box size for all answer boxes
BOX_WIDTH = 100
BOX_HEIGHT = 70

# Set initial top-left x, y and individual deltas for top and bottom answer rows per question
START_X = 1940   # CHANGE THESE VALUES!!!
START_Y = 615

# Y-offsets for each question's top answer box (relative to START_Y)
QUESTION_Y_OFFSETS = [0, 385, 755, 1120, 1440, 1875, 2315]  # 7 questions
# Per-question vertical spacing from top to bottom answer box
TOP_BOTTOM_DELTAS = [85, 85, 85, 85, 85, 130, 130]  # adjusted for Q4 and Q5

answer_boxes_coords = [
    [(START_X, START_Y + offset), (START_X, START_Y + offset + delta)]
    for offset, delta in zip(QUESTION_Y_OFFSETS, TOP_BOTTOM_DELTAS)
]

def pdf_to_images(pdf_path, dpi=300):
    return convert_from_path(pdf_path, dpi=dpi)

def extract_answers(image, coords):
    answers = []
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    for q_coords in coords:
        scores = []
        for idx, (x, y) in enumerate(q_coords):
            roi = gray[y:y+BOX_HEIGHT, x:x+BOX_WIDTH]
            blur = cv2.GaussianBlur(roi, (5, 5), 0)
            _, thresh = cv2.threshold(blur, 180, 255, cv2.THRESH_BINARY_INV)
            filled_ratio = np.sum(thresh) / 255 / thresh.size
            scores.append((idx + 1, filled_ratio))

        scores.sort(key=lambda x: -x[1])
        answers.append(scores[0][0])
    return answers

def draw_debug_image(image, coords, answers):
    output = image.copy()
    for q_idx, q_coords in enumerate(coords):
        selected_idx = answers[q_idx] - 1
        for i, (x, y) in enumerate(q_coords):
            color = (0, 255, 0) if i == selected_idx else (0, 0, 255)
            cv2.rectangle(output, (x, y), (x + BOX_WIDTH, y + BOX_HEIGHT), color, 5)
    return output

def make_output_paths(pdf_path):
    base = os.path.splitext(pdf_path)[0]
    output_dir = base
    os.makedirs(output_dir, exist_ok=True)
    per_q_file = os.path.join(output_dir, f"{os.path.basename(base)}_parsed_answers_perQ.csv")
    summary_file = os.path.join(output_dir, f"{os.path.basename(base)}_parsed_answers.csv")
    return output_dir, per_q_file, summary_file

def process_pdf(pdf_path):
    images = pdf_to_images(pdf_path)
    img = np.array(images[0])

    answers = extract_answers(img, answer_boxes_coords)
    debug_img = draw_debug_image(img, answer_boxes_coords, answers)

    base = os.path.splitext(os.path.basename(pdf_path))[0]
    output_dir, per_q_file, summary_file = make_output_paths(pdf_path)
    debug_img_path = os.path.join(output_dir, f"{base}_debug.png")

    cv2.imwrite(debug_img_path, debug_img)

    answer = []
    total_score = 0
    for i, raw in enumerate(answers):
        qnum = i + 1
        scored = SCORES[qnum][raw - 1]
        answer.append({"Question": qnum, "Raw": raw, "Score": scored})
        total_score += scored

    save_results(per_q_file, summary_file, answer, total_score)
    shutil.copy(pdf_path, os.path.join(output_dir, os.path.basename(pdf_path)))
    print(f"✅ Processed {pdf_path} → saved in {output_dir}/")

def save_results(per_q_file, summary_file, answer, total_score):
    pd.DataFrame(answer).to_csv(per_q_file, index=False)
    pd.DataFrame([{"Scale": "S-LANSS", "Total Score": total_score}]).to_csv(summary_file, index=False)

if __name__ == "__main__":
    for input_pdf in glob.glob("*_S-LANSS.pdf"):
        process_pdf(input_pdf)
