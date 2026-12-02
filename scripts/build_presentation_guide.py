"""Create a simple, presentation-ready guide for explaining FloodScope."""
from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/docx/FloodScope_Teacher_Presentation_Guide.docx'
BLACK = RGBColor(0, 0, 0)
GRAY = 'EDEDED'

def font(run, size=10.5, bold=False, italic=False):
    run.font.name = 'Times New Roman'
    run._element.get_or_add_rPr().rFonts.set(qn('w:ascii'), 'Times New Roman')
    run._element.get_or_add_rPr().rFonts.set(qn('w:hAnsi'), 'Times New Roman')
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = BLACK
    return run

def para(doc, text='', style='Normal', before=0, after=5, keep=False):
    p = doc.add_paragraph(style=style)
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.keep_together = keep
    if text:
        font(p.add_run(text))
    return p

def rich(doc, chunks, style='Normal', before=0, after=5, keep=False):
    p = doc.add_paragraph(style=style)
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.keep_together = keep
    for text, bold in chunks:
        font(p.add_run(text), bold=bold)
    return p

def heading(doc, text, level=1):
    p = doc.add_paragraph(style=f'Heading {level}')
    p.paragraph_format.keep_with_next = True
    font(p.add_run(text), size={1: 16, 2: 12.5, 3: 11}[level], bold=True)
    return p

def bullet(doc, text):
    p = doc.add_paragraph(style='List Bullet')
    p.paragraph_format.left_indent = Inches(.25)
    p.paragraph_format.first_line_indent = Inches(-.15)
    p.paragraph_format.space_after = Pt(3)
    font(p.add_run(text), size=10.5)
    return p

def question(doc, q, a):
    qline = rich(doc, [('Q. ', True), (q, True)], before=5, after=1, keep=True)
    qline.paragraph_format.keep_with_next = True
    para(doc, 'A. ' + a, after=5, keep=True)

def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:fill'), fill)
    tc_pr.append(shd)

def add_page_number(paragraph):
    run = paragraph.add_run()
    field = OxmlElement('w:fldSimple')
    field.set(qn('w:instr'), 'PAGE')
    run._r.addnext(field)

def create():
    d = Document()
    sec = d.sections[0]
    sec.page_width = Inches(8.27)
    sec.page_height = Inches(11.69)
    sec.top_margin = Inches(.68)
    sec.bottom_margin = Inches(.62)
    sec.left_margin = Inches(.78)
    sec.right_margin = Inches(.78)

    styles = d.styles
    styles['Normal'].font.name = 'Times New Roman'
    styles['Normal'].font.size = Pt(10.5)
    styles['Normal'].font.color.rgb = BLACK
    styles['Normal']._element.rPr.rFonts.set(qn('w:ascii'), 'Times New Roman')
    styles['Normal']._element.rPr.rFonts.set(qn('w:hAnsi'), 'Times New Roman')
    styles['Normal'].paragraph_format.line_spacing = 1.08
    for nm, sz in [('Heading 1', 16), ('Heading 2', 12.5), ('Heading 3', 11)]:
        styles[nm].font.name = 'Times New Roman'
        styles[nm].font.size = Pt(sz)
        styles[nm].font.bold = True
        styles[nm].font.color.rgb = BLACK
        styles[nm]._element.rPr.rFonts.set(qn('w:ascii'), 'Times New Roman')
        styles[nm]._element.rPr.rFonts.set(qn('w:hAnsi'), 'Times New Roman')
        styles[nm].paragraph_format.space_before = Pt(9)
        styles[nm].paragraph_format.space_after = Pt(4)
        styles[nm].paragraph_format.keep_with_next = True

    footer = sec.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.paragraph_format.space_before = Pt(0)
    font(footer.add_run('FloodScope · Teacher Presentation Guide     '), size=8)
    add_page_number(footer)

    # Cover: everything is editable text.
    for text, size, bold, after in [
        ('FLOODSCOPE', 20, True, 9),
        ('Machine Learning-Based Flood Risk Prediction', 16, True, 3),
        ('Using Environmental and Hydrological Data', 14, True, 22),
        ('TEAM PRESENTATION GUIDE', 13, True, 18),
    ]:
        p = d.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(after)
        font(p.add_run(text), size, bold)
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(5)
    font(p.add_run('A simple guide to explain the project, demonstrate the app, and answer questions'), 11)
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(14)
    font(p.add_run('Aman Kundal  ·  Ajay  ·  Nithin Sudhagar'), 11, bold=True)
    p = d.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    font(p.add_run('AL58 Research Methodology and Intellectual Property Rights'), 10.5)

    heading(d, 'The project in one sentence', 2)
    para(d, 'FloodScope uses historical rainfall, weather, soil-moisture and river-flow data to estimate whether a river gauge will cross its own high-flow threshold the next day, and tests how well that estimate transfers to later years and a held-out basin.', after=6)
    heading(d, 'The one point to remember', 2)
    para(d, 'This is a research prototype for high river flow. It does not forecast mapped flood inundation, damage, or an official emergency warning.', after=0)
    d.add_page_break()

    # Page 2: explain the problem and scope.
    heading(d, '1. What problem are we studying?', 1)
    para(d, 'River-flow records contain many normal days and relatively few extreme-flow days. A model can look accurate by mostly predicting “normal,” so the project focuses on identifying the start of high-flow conditions and evaluates performance with metrics suited to rare events.')
    heading(d, 'Aim and research question', 2)
    rich(d, [('Aim: ', True), ('Build and evaluate a trained machine-learning model that estimates next-day high-flow onset from recent catchment observations.', False)])
    rich(d, [('Research question: ', True), ('How does model performance change when we test on later years and on a basin excluded from model fitting?', False)])
    heading(d, 'What counts as a high-flow event?', 2)
    para(d, 'Each gauge gets its own historical 95th-percentile discharge threshold (q95). A positive event is when the next day’s discharge reaches or exceeds that gauge-specific threshold. For the “onset” task, the current day must still be below the threshold.')
    heading(d, 'Dataset and coverage', 2)
    bullet(d, 'Source: CAMELS-IND v2.2, a historical hydrometeorological dataset for catchments in Peninsular India.')
    bullet(d, 'Project subset: 2,156,544 daily records from 144 gauges across 14 basins, selected by coverage rules.')
    bullet(d, 'Inputs include rainfall, temperature, relative humidity, soil moisture, current and recent discharge, season and catchment attributes.')
    heading(d, 'Simple terms', 2)
    rich(d, [('Gauge: ', True), ('a station that measures river discharge.  ', False), ('q95: ', True), ('the flow value that historical daily discharge exceeded about 5% of the time at that gauge.  ', False), ('Onset: ', True), ('the transition from below q95 today to at or above q95 tomorrow.', False)])
    d.add_page_break()

    # Expanded data dictionary and feature explanation.
    heading(d, '2. Data and feature reference', 1)
    para(d, 'The model works with one row per gauge and date. Each row describes conditions available by the end of that day and a label for the following day. The source data are historical observations, not live weather forecasts.', after=7)
    heading(d, 'Main input groups', 2)
    feature_table = d.add_table(rows=1, cols=3)
    feature_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    feature_table.style = 'Table Grid'
    for i, label in enumerate(['Group', 'Examples used', 'Plain-language meaning']):
        c = feature_table.rows[0].cells[i]
        set_cell_shading(c, GRAY)
        c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        font(p.add_run(label), size=9.5, bold=True)
    for row in [
        ('Weather', 'Rainfall, min/max/average temperature, humidity', 'What the atmosphere was doing on the observation day.'),
        ('Recent weather', 'Rain totals over 1, 3, 7, 14 and 30 days; short-term changes; API; days since rain', 'How wet or dry the catchment has been recently.'),
        ('Soil moisture', 'Four soil-moisture layers and 1/3-day changes', 'How much water is stored at different soil depths.'),
        ('River flow', 'Current discharge, 1/2-day change, flow divided by q95', 'Current river state and distance from the high-flow threshold.'),
        ('Catchment and season', 'Area, elevation, slope, seasonal sine/cosine', 'Stable basin characteristics and the time of year.'),
    ]:
        cells = feature_table.add_row().cells
        for i, value in enumerate(row):
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            font(p.add_run(value), size=9)
    para(d, 'The activated F3 model uses 40 engineered features in these groups. Rainfall and soil-moisture windows are calculated from past observations only. It does not receive the next day’s flow as an input.', before=6)
    heading(d, 'Units and inference file', 2)
    bullet(d, 'Rainfall and normalized discharge: mm/day. Temperature: °C. Relative humidity: %. Soil moisture: kg/m². Catchment area: km².')
    bullet(d, 'A prediction CSV needs gauge_id, date, prcp and streamflow_observed. For the full feature set, include tmin, tmax, tavg, rel_hum and sm_lvl1 to sm_lvl4.')
    bullet(d, 'Provide at least 30 consecutive daily rows ending on the prediction cut-off date. Use catchment-mean weather inputs; an individual point sensor is not automatically equivalent.')
    bullet(d, 'Only supported gauge IDs can be scored because the saved model needs verified station metadata and a historical q95 threshold. Discharge in m³/s can be converted using the saved catchment area.')
    heading(d, 'How missing data are handled', 2)
    para(d, 'The daily calendar is checked so a missing date does not make a multi-day lag look like a one-day lag. A missing next-day flow is not silently labelled “normal.” Feature imputation is fitted on training data, and the saved imputer adds missing-value indicators. Prediction outputs disclose imputed optional inputs.')
    d.add_page_break()

    # Page 3: processing, training, and validation.
    heading(d, '3. How does the project work?', 1)
    steps = [
        ('1. Prepare the records. ', 'Align daily dates, check gauge coverage, retain missingness information and build daily catchment features.'),
        ('2. Define the target. ', 'Use each gauge’s 1980–1989 record only to calculate its q95 threshold. Those reference years are not used to fit or score the model.'),
        ('3. Build past-only features. ', 'Summarize recent rainfall and changes in weather, soil moisture and flow, alongside the current flow relative to q95. The model does not receive tomorrow’s flow.'),
        ('4. Split the data honestly. ', 'R1 tests later years at represented gauges. R3 also holds out basin 17 for testing; basin 08 is reserved for validation. Boundaries use 31-day gaps and events crossing splits are removed.'),
        ('5. Train and choose settings. ', 'Fit XGBoost on training data. Compare 12 sampled XGBoost configurations using validation average precision; calibration and decision thresholds are also selected without the test set.'),
        ('6. Test and show results. ', 'Evaluate once on held-out data, compare with simple baselines, and display predictions and evidence in a Streamlit dashboard.'),
    ]
    for lead, rest in steps:
        rich(d, [(lead, True), (rest, False)], after=7)
    heading(d, 'The trained model', 2)
    para(d, 'The saved primary model is XGBoost with 600 trees and 40 input features. It estimates a score for next-day onset; a validation-fitted calibration and threshold policy support probability and risk-band display. The saved artifact includes preprocessing and the gauge thresholds needed for supported-station inference.')
    heading(d, 'Why test two regimes?', 2)
    para(d, 'R1 asks whether the model works in future years where gauges and basins are represented in training. R3 is a harder transfer check: later-year predictions in a basin withheld from model fitting. The R3 test covers one basin, so it cannot establish performance across all unseen basins.')
    d.add_page_break()

    heading(d, '4. Training and evaluation design', 1)
    para(d, 'Keep three ideas separate: training fits the model; validation chooses model settings and operating rules; testing estimates performance on data not used for those choices.', after=6)
    design = d.add_table(rows=1, cols=3)
    design.alignment = WD_TABLE_ALIGNMENT.CENTER
    design.style = 'Table Grid'
    for i, label in enumerate(['Part', 'What is held out?', 'What it tells us']):
        c = design.rows[0].cells[i]
        set_cell_shading(c, GRAY)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        font(p.add_run(label), size=9.5, bold=True)
    for row in [
        ('Threshold reference', '1980–1989 gauge history', 'Defines each gauge’s q95; no model fit or test scoring.'),
        ('R1 training', '1990–2009 in represented basins', 'Fits the primary temporal model (958,908 training rows).'),
        ('R1 validation', '2010–2014, divided into separated blocks', 'Candidate selection, calibration, and risk-threshold choices.'),
        ('R1 test', '2015–2020 at represented basins', 'Future-time performance (168,313 rows; 2,002 positives).'),
        ('R3 test', 'Basin 17 plus future years', 'Transfer to one basin omitted from model fitting (5,512 rows; 105 positives); basin 08 is validation.'),
    ]:
        cells = design.add_row().cells
        for i, value in enumerate(row):
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            font(p.add_run(value), size=9)
    heading(d, 'Leakage safeguards in simple terms', 2)
    bullet(d, 'Never use tomorrow’s discharge, future dates or event outcomes to build today’s predictors.')
    bullet(d, 'Keep time periods and held-out basins out of model fitting. Use at least 31 days of separation at relevant split boundaries.')
    bullet(d, 'Remove high-flow event groups that cross a split boundary, so one event cannot partly appear in train and test.')
    bullet(d, 'Fit imputation and model selection on training/validation data. Freeze calibration and risk thresholds before evaluating the test set.')
    heading(d, 'Which experiments were run?', 2)
    para(d, 'The full 144-gauge run reported here executed R1 and R3 with XGBoost and three fixed references: gauge-month climatology, discharge persistence and a 3-day rainfall rule. The codebase also supports event-grouped random (R0) and held-out-basin (R2) designs, plus other model families and feature sets. Do not present those supported options as if they were all completed in this full run.')
    heading(d, 'Model settings worth knowing', 2)
    para(d, 'The saved R1 estimator uses 600 boosted trees, maximum depth 6, learning rate 0.08, 0.9 row and feature sampling, and a fixed random seed of 42. A positive-class weight addresses the rarity of high-flow rows. These are recorded model settings, not a claim that each is optimal for every catchment.')
    d.add_page_break()

    # Results with baseline comparisons and error counts.
    heading(d, '5. What did we measure?', 1)
    para(d, 'These are measured results from the trained run, not illustrative numbers. The positive class is rare: 2,002 of 168,313 R1 test rows and 105 of 5,512 R3 test rows were positive.', after=6)
    table = d.add_table(rows=1, cols=5)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Table Grid'
    headers = ['Test setting', 'PR-AUC', 'Recall', 'Precision', 'Test rows / positives']
    for i, value in enumerate(headers):
        cell = table.rows[0].cells[i]
        set_cell_shading(cell, GRAY)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        font(p.add_run(value), size=9, bold=True)
    for row in [
        ('R1 · later years', '0.313', '71.5%', '17.7%', '168,313 / 2,002'),
        ('R3 · new basin + later years', '0.192', '40.0%', '28.2%', '5,512 / 105'),
    ]:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            p = cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            font(p.add_run(value), size=9.5)
    heading(d, 'How to explain the metrics', 2)
    bullet(d, 'PR-AUC (average precision): how well the model ranks rare positive events above normal days across thresholds. It is not “accuracy” or a percent correct.')
    bullet(d, 'Recall: the share of actual high-flow onsets detected. R1 recall 71.5% means the model found about 7 in 10 positive test rows at its selected threshold.')
    bullet(d, 'Precision: the share of model alarms that were actually positive. R1 precision 17.7% means false alarms are common and must be considered.')
    heading(d, 'What is the result saying?', 2)
    para(d, 'XGBoost outperformed the tested climatology and rainfall-rule baselines on PR-AUC in both reported test regimes. Performance was weaker in the held-out-basin R3 test, especially for recall. The R1 and R3 test populations differ, so their gap is descriptive, not a controlled causal comparison.')
    heading(d, 'What should we not claim?', 2)
    bullet(d, 'Do not say “95% accurate” as proof of success; normal days dominate the dataset.')
    bullet(d, 'Do not call this an inundation map, a live flood forecast, or a safety-warning system.')
    bullet(d, 'Do not claim statistical significance, universal basin transfer, or a new scientific discovery from one seed and one held-out test basin.')
    heading(d, 'Baseline comparison', 2)
    baseline = d.add_table(rows=1, cols=3)
    baseline.alignment = WD_TABLE_ALIGNMENT.CENTER
    baseline.style = 'Table Grid'
    for i, label in enumerate(['Model / reference', 'R1 PR-AUC', 'R3 PR-AUC']):
        c = baseline.rows[0].cells[i]
        set_cell_shading(c, GRAY)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        font(p.add_run(label), size=9.5, bold=True)
    for row in [('XGBoost', '0.3131', '0.1917'), ('Climatology', '0.0621', '0.0238'), ('3-day rainfall rule', '0.0514', '0.0349'), ('Persistence', '0.0119', '0.0190')]:
        cells = baseline.add_row().cells
        for i, value in enumerate(row):
            p = cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i else WD_ALIGN_PARAGRAPH.LEFT
            font(p.add_run(value), size=9.5)
    para(d, 'In this onset task, persistence predicts no new onset because current flow must already be below q95. Its near-zero PR-AUC is therefore an expected weak reference, not a competitor designed for this exact question.', before=5)
    heading(d, 'What do the errors look like?', 2)
    para(d, 'At the validation-selected R1 threshold, the test confusion counts were 1,432 detected positives, 570 missed positives, 6,646 false alarms and 159,665 correctly rejected normal rows. In R3, the counts were 42 detected positives, 63 missed positives, 107 false alarms and 5,300 correctly rejected normal rows. The threshold represents a policy choice; changing it trades recall against precision.')
    d.add_page_break()

    # Page 5: presentation outline and demo instructions.
    heading(d, '6. A short presentation plan', 1)
    para(d, 'Suggested 5-minute flow. Each speaker should explain only the part they know; adjust the split if your team’s actual work differs.', after=6)
    rich(d, [('Aman · problem and scope (about 1 minute): ', True), ('Introduce the high-flow problem, project aim, data source and the important distinction between high-flow risk and actual inundation.', False)], after=7)
    rich(d, [('Ajay · data and model (about 1.5 minutes): ', True), ('Explain q95, onset, past-only inputs, train/validation/test separation, XGBoost and the two evaluation regimes.', False)], after=7)
    rich(d, [('Nithin Sudhagar · results and dashboard (about 1.5 minutes): ', True), ('Show the measured metrics, explain recall and precision, walk through one dashboard page and state the limits and next steps.', False)], after=7)
    rich(d, [('Team close (about 1 minute): ', True), ('Summarize what worked, where transfer was weaker, and what needs to be tested before real-world use.', False)], after=8)
    heading(d, 'A ready-to-say opening', 2)
    para(d, '“Our project, FloodScope, is a research prototype that uses past catchment observations to estimate whether a river gauge will cross its own high-flow threshold the next day. We trained an XGBoost model on CAMELS-IND records and tested it on future years and a held-out basin. It predicts a discharge-based high-flow proxy, not flooded land or an official warning.”', after=7)
    heading(d, 'Live demo checklist', 2)
    bullet(d, 'Open the project folder and start it with .\\run.ps1. Then open http://localhost:8501 in a browser.')
    bullet(d, 'Show Catchment explorer for the gauge timeline and next-day estimate.')
    bullet(d, 'Show Model evaluation for the R1 and R3 metrics and the confusion matrix.')
    bullet(d, 'If time permits, open Predict new observations and use “Predict using the real example.” For a new CSV, the app requires 30 consecutive daily rows per supported gauge.')
    bullet(d, 'If the live app or network fails, use screenshots or prepared result tables. Explain the same numbers; do not improvise a new result.')
    d.add_page_break()

    heading(d, '7. How the software is organized', 1)
    para(d, 'FloodScope is a Python and Streamlit application. The user interface calls the same saved inference and evaluation code that produced the documented results; the dashboard is not a separate hand-written demonstration model.', after=7)
    app_parts = d.add_table(rows=1, cols=2)
    app_parts.alignment = WD_TABLE_ALIGNMENT.CENTER
    app_parts.style = 'Table Grid'
    for i, label in enumerate(['Project part', 'What it does']):
        c = app_parts.rows[0].cells[i]
        set_cell_shading(c, GRAY)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        font(p.add_run(label), size=9.5, bold=True)
    for row in [
        ('app.py', 'Streamlit screens, charts, controls, CSV upload and result display.'),
        ('floodrisk/data.py', 'Input checks, daily alignment and past-only feature engineering.'),
        ('floodrisk/splits.py', 'Gauge-specific thresholds, onset labels, event grouping and evaluation partitions.'),
        ('floodrisk/models.py', 'XGBoost pipeline, baseline predictors, calibration and saved model utilities.'),
        ('floodrisk/experiment.py', 'Training, validation-only selection, held-out scoring and artifact saving.'),
        ('floodrisk/inference.py', 'Checks a new history and produces next-day predictions with the saved model.'),
        ('artifacts/trained_full and models/', 'Saved model bundles, model card, predictions, metrics and supported-gauge information.'),
    ]:
        cells = app_parts.add_row().cells
        for i, value in enumerate(row):
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            font(p.add_run(value), size=9.5)
    heading(d, 'What each dashboard page is for', 2)
    bullet(d, 'Catchment explorer: inspect an available gauge, its history, threshold and next-day estimate; scenario changes are exploratory and not causal experiments.')
    bullet(d, 'Predict new observations: validate a supported-gauge CSV, run saved-model inference and download predictions. Missing optional weather fields are reported if imputed.')
    bullet(d, 'Model evaluation: compare measured metrics, confusion counts, calibration checks, PR curves, basin/season breakdowns and missed positives.')
    bullet(d, 'Data & methodology: show coverage, split rules, feature scope and source/provenance notes.')
    heading(d, 'Research method and intellectual property', 2)
    para(d, 'The project is applied, quantitative and empirical: it builds software and evaluates it on observed historical records. It is a retrospective model comparison, not a randomized experiment or causal study. No new patentable invention or algorithmic novelty is claimed. Original code, diagrams and written materials may have copyright protection; ownership depends on institutional, employment and contributor agreements. Attribute CAMELS-IND and source providers, and confirm applicable data-use/licensing terms before redistribution.')
    d.add_page_break()

    # Pages 6-7: teacher Q&A.
    heading(d, '8. Questions the teacher may ask', 1)
    question(d, 'What exactly does the model predict?', 'Whether next-day discharge at a supported gauge reaches or exceeds that gauge’s historical q95 threshold, for rows where current flow is below q95. It does not predict flooded area.')
    question(d, 'Why use a 95th-percentile threshold?', 'It gives each gauge a flow-based definition of an unusually high day while respecting differences in river size. It is a research label, not a universal government flood-danger level.')
    question(d, 'Why predict onset instead of just high flow?', 'The task focuses on the start of an event. If today is already above q95, the row is outside the onset model’s eligible population and the app withholds an onset probability.')
    question(d, 'Where did the data come from?', 'CAMELS-IND v2.2, a historical catchment dataset with meteorological, soil-moisture, river-flow and catchment information. We used a coverage-selected subset of 144 gauges in 14 basins.')
    question(d, 'Why did you use 144 gauges rather than every station in the archive?', 'A station had to have enough observed flow across the reference, training, validation and test periods for this protocol. Selection followed coverage rules, not model performance. The conclusions apply to this eligible subset, not automatically to every Indian basin.')
    question(d, 'Is this primary or secondary data, and what kind of study is it?', 'The environmental measurements are secondary historical data from an existing dataset. The project is an applied, quantitative, empirical model-comparison study using retrospective observations; it does not randomly assign treatments or establish causation.')
    question(d, 'How did you avoid leakage?', 'We used earlier years for training and later years for testing, separated boundaries by at least 31 days, removed events crossing split boundaries, and chose model settings, calibration and thresholds on validation data rather than test data.')
    question(d, 'Why use 1980–1989 separately?', 'That period defines each gauge’s historical threshold only. It is not used for model fitting or scoring. This lets us define the outcome at a held-out basin with historical gauge information, so our test is not truly ungauged.')
    question(d, 'Why XGBoost?', 'It is a strong tree-boosting method for structured tabular data and can model nonlinear relationships. We tested it against simple baselines; we do not claim it is best for every basin or data source.')
    question(d, 'Why does precision look low?', 'High-flow onsets are rare, so even a model that finds many positives can produce many false alarms. R1 precision was 17.7%; this means alarm quality is a real limitation, not something to hide.')
    question(d, 'Why report PR-AUC instead of only accuracy?', 'Accuracy can be misleading when almost all days are normal. PR-AUC focuses on ranking the rare positive class and makes the precision-recall tradeoff visible.')
    question(d, 'Does a PR-AUC of 0.313 mean 31.3% of predictions are correct?', 'No. PR-AUC summarizes the precision-recall curve over many possible thresholds. The precision at the selected R1 operating threshold was 17.7%; recall was 71.5%.')
    question(d, 'What do R1 and R3 mean?', 'R1 is a future-year test at represented basins. R3 combines later years with a basin withheld from model fitting. R3 is the more demanding transfer test, but here it covers only basin 17.')
    question(d, 'Can this issue a real warning today?', 'No. The trained model can score historical-style daily input for supported gauges, but the project has not verified real-time input availability, live forecasting, inundation accuracy or safety performance.')
    question(d, 'What are the main limitations and next steps?', 'The study uses one seed and one held-out test basin; thresholds require historical flow at each gauge; false alarms and missed events remain; and discharge exceedance is not inundation. Next steps are repeated seeds, rotating basin tests, improved calibration, operational input checks and validation against observed inundation data.')
    question(d, 'Why do we need 30 consecutive days for a new prediction?', 'Several features summarize rain, soil moisture and flow over windows as long as 30 days. A complete daily sequence makes those rolling values consistent with training; missing recent calendar days are rejected rather than compressed.')
    question(d, 'How did you handle missing values?', 'The daily calendar is checked first. Missing labels are excluded rather than changed to negative outcomes. A median imputer is fitted on training data for missing model inputs, with missingness indicators; optional imputation is disclosed in predictions.')
    question(d, 'Why calibrate the model?', 'A tree model’s raw score is not automatically a trustworthy probability. The saved pipeline fits isotonic calibration on a separate validation block and checks Brier performance; if the check fails, the app can withhold numeric probabilities.')
    question(d, 'How were risk thresholds chosen?', 'The decision threshold is selected on a validation policy block to target a chosen recall level, then frozen before testing. The target is not guaranteed on test data: observed R1 recall was about 71.5%, not 80%.')
    question(d, 'Did you train Logistic Regression, Random Forest and Decision Tree in the expanded run?', 'Those model families are implemented and were used in an earlier smaller study. The expanded full-data run documented here trained XGBoost and compared it with three fixed baselines; do not mix the two result tables.')
    question(d, 'What is the project’s contribution if the algorithm is not new?', 'The project combines a working saved-model workflow with careful time and basin holdouts, rare-event metrics and an interactive way to inspect results. We present this as an applied evaluation contribution, not a claim that we invented XGBoost or a new flood-prediction algorithm.')
    question(d, 'Is the model statistically significant?', 'We have not established that. The expanded run uses one fixed seed and one combined held-out-basin test, so its results are descriptive. Repeated seeds and rotating basin tests are needed for stronger uncertainty claims.')
    question(d, 'What are the study variables or hypotheses?', 'The analysis compares prediction systems and evaluation regimes; outcomes include PR-AUC, recall and precision on held-out data. A reasonable hypothesis is that combined time-and-basin transfer may reduce average precision, but the current R1 and R3 test populations are not paired, so their gap is descriptive and no significance claim is supported.')
    question(d, 'Why did you use q95 rather than q99?', 'The expanded run used q95 as its prespecified main high-flow label. q99 is supported as a possible sensitivity analysis, but it was not part of this measured expanded run; with fewer positive days it would need careful sample-size and event analysis.')
    question(d, 'Could you increase precision?', 'A stricter alarm threshold can reduce false alarms but usually also misses more real events. The project chooses a validation-based operating point and reports both precision and recall; changing it should be decided on validation data and then checked on a fresh test set.')
    question(d, 'Why might performance be weaker in R3?', 'The held-out basin can have different hydrology, flow measurement patterns, climate and event frequency from training basins. R3 has only 105 positive test rows in basin 17, so its estimated performance is also uncertain.')
    question(d, 'What if the gauge is unknown or current flow is already high?', 'An unknown gauge is rejected because the model needs verified station attributes and a historical threshold. If current flow is already at or above q95, the onset model reports that condition and does not issue an onset probability.')
    question(d, 'Is CAMELS-IND all the project’s own data?', 'No. The hydrometeorological measurements are secondary historical data from the CAMELS-IND archive and its cited providers. The project’s own outputs are the prepared features, trained model, predictions, metrics and dashboard.')
    question(d, 'What IP protection are we claiming?', 'We are not claiming a patent on the model or the flood-prediction idea. We should credit third-party data and libraries, preserve contributors’ authorship records and follow institute rules; ownership and data redistribution rights must be verified before publication or release.')
    d.add_page_break()

    heading(d, 'Quick revision sheet', 1)
    heading(d, 'Numbers worth remembering', 2)
    for text in [
        '2.16 million daily records · 144 gauges · 14 basins',
        '1980–1989: threshold reference only',
        'R1 test: PR-AUC 0.313 · recall 71.5% · precision 17.7%',
        'R3 test: PR-AUC 0.192 · recall 40.0% · precision 28.2%',
        'Trained estimator: XGBoost · 600 trees · 40 features',
    ]:
        bullet(d, text)
    heading(d, 'Five safe statements to use', 2)
    for text in [
        '“The model predicts next-day high-flow onset based on a gauge-specific historical threshold.”',
        '“The results are measured on held-out historical rows.”',
        '“The R3 result is a single held-out-basin transfer check.”',
        '“High-flow exceedance is a proxy; we did not predict inundation.”',
        '“Our current results are promising for research but are not an operational warning service.”',
    ]:
        bullet(d, text)
    heading(d, 'If you do not know an answer', 2)
    para(d, 'Say what the project has measured, identify what is still untested, and avoid guessing. A good answer is: “That is a useful extension. We have not tested it yet, so we would need a separate experiment before making that claim.”')
    heading(d, 'Project files for follow-up', 2)
    bullet(d, 'docs/FULL_TRAINING_RESULTS.md - detailed metrics and split counts.')
    bullet(d, 'docs/TRAINING_GUIDE.md - how the full model was trained and used.')
    bullet(d, 'models/model_card.json - saved model settings and exact test metrics.')
    bullet(d, 'README.md - setup, dashboard and project structure.')

    d.core_properties.title = 'FloodScope Teacher Presentation Guide'
    d.core_properties.subject = 'Plain-language project overview, demo plan, and likely questions'
    d.core_properties.author = 'FloodScope project team'
    OUT.parent.mkdir(parents=True, exist_ok=True)
    d.save(OUT)
    print(OUT)

if __name__ == '__main__':
    create()
