# PedsQL_parse_questionnaire.py

import os
import glob
import shutil
import cv2
import numpy as np
import pandas as pd
from pdf2image import convert_from_path

SECTIONS = [
    ("Physical", 8),
    ("Emotional", 5),
    ("Social", 5),
    ("School", 5),
    ("General Fatigue", 6),
    ("Sleep Fatigue", 6),
    ("Cognitive Fatigue", 6),
]

ANSWER_VALUES = [0, 1, 2, 3, 4]
TRANSFORMED_SCORES = {0: 100, 1: 75, 2: 50, 3: 25, 4: 0}
NUM_CHOICES = len(ANSWER_VALUES)

def make_grid_coords(x0, y0, x_step, y_step, n_rows, y_offset=0):
    x_coords = [x0 + i * x_step for i in range(NUM_CHOICES + 1)]
    y_start = y0 + y_offset
    y_coords = [y_start + i * y_step for i in range(n_rows + 1)]
    return y_coords, x_coords

def get_template_coords_c():
    x1, y1 = 1410, 680
    x2, y2 = 1335, 750
    x1_step, y1_step = 170, 73
    x2_step, y2_step = 180, 58

    y_coords_physical = [y1, y1 + 105]
    for _ in range(7):
        y_coords_physical.append(y_coords_physical[-1] + y1_step)

    return {
        "Physical": {
            "y_coords": y_coords_physical,
            "x_coords": make_grid_coords(x1, y1, x1_step, y1_step, 8)[1],
        },
        "Emotional": {
            "y_coords": make_grid_coords(x1, y1 + 770, x1_step, y1_step, 5)[0],
            "x_coords": make_grid_coords(x1, y1, x1_step, y1_step, 5)[1],
        },
        "Social": {
            "y_coords": make_grid_coords(x1, y1 + 1280, x1_step, y1_step, 5)[0],
            "x_coords": make_grid_coords(x1, y1, x1_step, y1_step, 5)[1],
        },
        "School": {
            "y_coords": make_grid_coords(x1, y1 + 1795, x1_step, y1_step, 5)[0],
            "x_coords": make_grid_coords(x1, y1, x1_step, y1_step, 5)[1],
        },
        "General Fatigue": {
            "y_coords": make_grid_coords(x2, y2, x2_step, y2_step, 6)[0],
            "x_coords": make_grid_coords(x2, y2, x2_step, y2_step, 6)[1],
        },
        "Sleep Fatigue": {
            "y_coords": make_grid_coords(x2, y2 + 485, x2_step, y2_step, 6)[0],
            "x_coords": make_grid_coords(x2, y2, x2_step, y2_step, 6)[1],
        },
        "Cognitive Fatigue": {
            "y_coords": make_grid_coords(x2, y2 + 970, x2_step, y2_step, 6)[0],
            "x_coords": make_grid_coords(x2, y2, x2_step, y2_step, 6)[1],
        },
    }

def get_template_coords_p():
    x1, y1 = 1405, 630
    x2, y2 = 1360, 650
    x1_step, y1_step = 179, 73
    x2_step, y2_step = 180, 57

    y_coords_social = [y1 + 1260]
    for _ in range(3):
        y_coords_social.append(y_coords_social[-1] + y1_step)
    y_coords_social.append(y_coords_social[-1] + 110)
    y_coords_social.append(y_coords_social[-1] + y1_step)

    return {
        "Physical": {
            "y_coords": make_grid_coords(x1, y1, x1_step, y1_step, 8)[0],
            "x_coords": make_grid_coords(x1, y1, x1_step, y1_step, 8)[1],
        },
        "Emotional": {
            "y_coords": make_grid_coords(x1, y1 + 740, x1_step, y1_step, 5)[0],
            "x_coords": make_grid_coords(x1, y1, x1_step, y1_step, 5)[1],
        },
        "Social": {
            "y_coords": y_coords_social,
            "x_coords": make_grid_coords(x1, y1, x1_step, y1_step, 5)[1],
        },
        "School": {
            "y_coords": make_grid_coords(x1, y1 + 1820, x1_step, y1_step, 5)[0],
            "x_coords": make_grid_coords(x1, y1, x1_step, y1_step, 5)[1],
        },
        "General Fatigue": {
            "y_coords": make_grid_coords(x2, y2, x2_step, y2_step, 6)[0],
            "x_coords": make_grid_coords(x2, y2, x2_step, y2_step, 6)[1],
        },
        "Sleep Fatigue": {
            "y_coords": make_grid_coords(x2, y2 + 495, x2_step, y2_step, 6)[0],
            "x_coords": make_grid_coords(x2, y2, x2_step, y2_step, 6)[1],
        },
        "Cognitive Fatigue": {
            "y_coords": make_grid_coords(x2, y2 + 990, x2_step, y2_step, 6)[0],
            "x_coords": make_grid_coords(x2, y2, x2_step, y2_step, 6)[1],
        },
    }

def make_output_paths(pdf_path):
    base = os.path.splitext(pdf_path)[0]
    output_dir = base
    os.makedirs(output_dir, exist_ok=True)
    per_q_file = os.path.join(output_dir, f"{os.path.basename(base)}_parsed_answers_perQ.csv")
    summary_file = os.path.join(output_dir, f"{os.path.basename(base)}_parsed_answers.csv")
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
        for col in range(NUM_CHOICES):
            left = x_coords[col]
            right = x_coords[col + 1]
            box = question_img[:, left:right]
            intensity = box.mean()
            values.append((ANSWER_VALUES[col], intensity))

        values.sort(key=lambda x: x[1])
        selected = values[0][0]
        answers.append(selected)
    return answers

def draw_debug_image(image, y_coords, x_coords, answers):
    h, w = image.shape[:2]
    output = image.copy()

    for y in y_coords:
        cv2.line(output, (0, y), (w, y), (0, 0, 255), 5)

    for x in x_coords:
        cv2.line(output, (x, 0), (x, h), (255, 0, 0), 5)

    for i, y in enumerate(y_coords[:-1]):
        top = y
        bottom = y_coords[i + 1]
        selected_col = answers[i]
        left = x_coords[selected_col]
        right = x_coords[selected_col + 1]
        cx = (left + right) // 2
        cy = (top + bottom) // 2
        cv2.circle(output, (cx, cy), 30, (0, 255, 0), 10)

    return output

def process_pdf(pdf_path):
    images = pdf_to_images(pdf_path)
    all_answers = []
    section_scores = []
    question_counter = 1
    total_transformed = []
    fatigue_transformed = []

    if "_C_PedsQL" in pdf_path:
        template_coords = get_template_coords_c()
    elif "_P_PedsQL" in pdf_path:
        template_coords = get_template_coords_p()
    else:
        raise ValueError("Cannot determine template type from filename")

    base = os.path.splitext(os.path.basename(pdf_path))[0]

    for i, (section, num_questions) in enumerate(SECTIONS):
        img = np.array(images[i // 4])

        coords = template_coords[section]
        y_coords = coords["y_coords"]
        x_coords = coords["x_coords"]

        if len(y_coords) != num_questions + 1:
            raise ValueError(f"Section '{section}' must have {num_questions + 1} y-coordinates")
        if len(x_coords) != NUM_CHOICES + 1:
            raise ValueError(f"Section '{section}' must have {NUM_CHOICES + 1} x-coordinates")

        answers = extract_answers(img, y_coords, x_coords)
        debug_img = draw_debug_image(img, y_coords, x_coords, answers)

        output_dir, _, _ = make_output_paths(pdf_path)
        debug_filename = f"{base}_{i+1}_{section}_debug.png"
        cv2.imwrite(os.path.join(output_dir, debug_filename), debug_img)

        transformed = [TRANSFORMED_SCORES[a] for a in answers]

        for raw, tfm in zip(answers, transformed):
            all_answers.append({
                'section': section,
                'question': question_counter,
                'score': raw,
                'transformed': tfm
            })
            question_counter += 1

        valid = [s for s in transformed if s is not None]
        if len(valid) >= num_questions / 2:
            section_scores.append({'section': section, 'mean_transformed': np.mean(valid)})

        if section in ["Physical", "Emotional", "Social", "School"]:
            total_transformed.extend(valid)
        if section in ["General Fatigue", "Sleep Fatigue", "Cognitive Fatigue"]:
            fatigue_transformed.extend(valid)

    if len(total_transformed) >= 23:
        section_scores.append({"section": "Total", "mean_transformed": np.mean(total_transformed)})
    if len(fatigue_transformed) >= 18:
        section_scores.append({"section": "Total Fatigue", "mean_transformed": np.mean(fatigue_transformed)})

    return all_answers, section_scores

def save_results(per_q_file, summary_file, answers, scores):
    pd.DataFrame(answers).to_csv(per_q_file, index=False)
    pd.DataFrame(scores).to_csv(summary_file, index=False)

if __name__ == '__main__':
    pdf_files = glob.glob("*_PedsQL.pdf")

    for input_pdf in pdf_files:
        answers, scores = process_pdf(input_pdf)
        output_dir, per_q_file, summary_file = make_output_paths(input_pdf)

        save_results(per_q_file, summary_file, answers, scores)

        shutil.copy(input_pdf, os.path.join(output_dir, os.path.basename(input_pdf)))

        print(f"✅ Processed {input_pdf} → saved in {output_dir}/")
