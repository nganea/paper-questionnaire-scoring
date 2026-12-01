# STAI_parse_questionnaire.py

import os
import glob
import shutil
import cv2
import numpy as np
import pandas as pd
from pdf2image import convert_from_path

# 4-point Likert scale for STAI
COLUMNS = [1, 2, 3, 4]
REVERSE_STATE = {1, 2, 5, 8, 10, 11, 15, 16, 19, 20}
REVERSE_TRAIT = {21, 23, 26, 27, 30, 33, 34, 36, 39}

# Coordinate generation parameters
STATE_X_BASE = 1760   # State Anxiety - CHANGE THESE VALUES!!!
STATE_Y_BASE = 1025
TRAIT_X_BASE = 1745   # Trait Anxiety - CHANGE THESE VALUES!!!
TRAIT_Y_BASE = 1220

# Constants
STATE_X_STEP = 100
STATE_Y_STEP = 82
TRAIT_X_STEP = 100
TRAIT_Y_STEP = 85


# Replace with actual coordinates after calibration
template_coords = {
    "State": {
        "y_coords": [STATE_Y_BASE + STATE_Y_STEP * i for i in range(21)],
        "x_coords": [STATE_X_BASE + STATE_X_STEP * i for i in range(5)]
    },
    "Trait": {
        "y_coords": [TRAIT_Y_BASE + TRAIT_Y_STEP * i for i in range(21)],
        "x_coords": [TRAIT_X_BASE + TRAIT_X_STEP * i for i in range(5)]
    }
}

def make_output_paths(pdf_path):
    base = os.path.splitext(pdf_path)[0]
    output_dir = base
    os.makedirs(output_dir, exist_ok=True)
    per_q_file = os.path.join(output_dir, f"{os.path.basename(base)}_parsed_answers_perQ.csv")
    summary_file = os.path.join(output_dir, f"{os.path.basename(base)}_parsed_summary.csv")
    return output_dir, per_q_file, summary_file

def pdf_to_images(pdf_path, dpi=300):
    return convert_from_path(pdf_path, dpi=dpi)

def extract_answers(image, y_coords, x_coords):
    answers = []
    blue_channel = image[:, :, 0]

    for i, y in enumerate(y_coords[:-1]):
        top = y
        bottom = y_coords[i + 1]
        question_img = blue_channel[top:bottom, :]

        values = []
        for col in range(len(COLUMNS)):
            left = x_coords[col]
            right = x_coords[col + 1]
            box = question_img[:, left:right]
            intensity = box.mean()
            values.append((COLUMNS[col], intensity))

        values.sort(key=lambda x: x[1])
        selected = values[0][0]
        answers.append(selected)
    return answers

def draw_debug_image(image, y_coords, x_coords, answers):
    h, w = image.shape[:2]
    output = image.copy()

    for y in y_coords:
        cv2.line(output, (0, y), (w, y), (0, 0, 255), 2)
    for x in x_coords:
        cv2.line(output, (x, 0), (x, h), (255, 0, 0), 2)

    for i, y in enumerate(y_coords[:-1]):
        top = y
        bottom = y_coords[i + 1]
        selected_col = answers[i] - 1
        left = x_coords[selected_col]
        right = x_coords[selected_col + 1]
        cx = (left + right) // 2
        cy = (top + bottom) // 2
        cv2.circle(output, (cx, cy), 30, (0, 255, 0), 10)

    return output

def process_pdf(pdf_path):
    images = pdf_to_images(pdf_path)
    all_answers = []
    total_state, total_trait = 0, 0
    base = os.path.splitext(os.path.basename(pdf_path))[0]
    output_dir, _, _ = make_output_paths(pdf_path)

    for idx, (form, reverse_set) in enumerate([("State", REVERSE_STATE), ("Trait", REVERSE_TRAIT)]):
        img = np.array(images[idx])
        coords = template_coords[form]
        y_coords, x_coords = coords["y_coords"], coords["x_coords"]

        answers = extract_answers(img, y_coords, x_coords)
        debug_img = draw_debug_image(img, y_coords, x_coords, answers)
        debug_filename = f"{base}_debug_page_{form}.png"
        cv2.imwrite(os.path.join(output_dir, debug_filename), debug_img)

        for i, raw in enumerate(answers):
            item_num = idx * 20 + i + 1
            if item_num in reverse_set:
                scored = 5 - raw
            else:
                scored = raw
            all_answers.append({
                "form": form,
                "item": item_num,
                "raw": raw,
                "scored": scored
            })
            if form == "State":
                total_state += scored
            else:
                total_trait += scored

    return all_answers, total_state, total_trait

def save_results(per_q_file, summary_file, answers, total_state, total_trait):
    pd.DataFrame(answers).to_csv(per_q_file, index=False)
    pd.DataFrame([
        {"Scale": "State Anxiety", "Score": total_state},
        {"Scale": "Trait Anxiety", "Score": total_trait}
    ]).to_csv(summary_file, index=False)

if __name__ == '__main__':
    pdf_files = glob.glob("*_STAI.pdf")
    for input_pdf in pdf_files:
        answers, total_state, total_trait = process_pdf(input_pdf)
        output_dir, per_q_file, summary_file = make_output_paths(input_pdf)
        save_results(per_q_file, summary_file, answers, total_state, total_trait)
        shutil.copy(input_pdf, os.path.join(output_dir, os.path.basename(input_pdf)))
        print(f"✅ Processed {input_pdf} → saved in {output_dir}/")
