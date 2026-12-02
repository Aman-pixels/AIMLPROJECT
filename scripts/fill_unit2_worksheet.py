"""Create the project-specific completed AL58 Unit II worksheet."""
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak

OUT = Path('output/pdf/AL58_Unit_2_Flood_Risk_Worksheet_Completed.pdf')
NAVY = colors.HexColor('#18334B')
TEAL = colors.HexColor('#087F75')
INK = colors.HexColor('#253746')
MUTED = colors.HexColor('#5E7180')
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='MainTitle', parent=styles['Title'], fontName='Helvetica-Bold', fontSize=18,
    leading=21, textColor=NAVY, alignment=TA_CENTER, spaceAfter=2*mm))
styles.add(ParagraphStyle(name='Sub', parent=styles['Normal'], fontName='Helvetica', fontSize=8,
    leading=10, textColor=MUTED, alignment=TA_CENTER, spaceAfter=4*mm))
styles.add(ParagraphStyle(name='SectionBand', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=10.5,
    leading=13, textColor=colors.white, backColor=NAVY, borderPadding=(5,7,5,7), spaceBefore=2.5*mm,
    spaceAfter=1.3*mm, keepWithNext=True))
styles.add(ParagraphStyle(name='Q', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=8.6,
    leading=10, textColor=TEAL, spaceBefore=1.3*mm, spaceAfter=.3*mm, keepWithNext=True))
styles.add(ParagraphStyle(name='A', parent=styles['BodyText'], fontName='Helvetica', fontSize=7.8,
    leading=9.3, textColor=INK, spaceAfter=.6*mm))
styles.add(ParagraphStyle(name='Note', parent=styles['BodyText'], fontName='Helvetica', fontSize=7,
    leading=8.4, textColor=MUTED, spaceAfter=.5*mm))

def P(s, style='A'):
    return Paragraph(s, styles[style])

def Q(q, a):
    return [P(q, 'Q'), P(a)]

def footer(canvas, doc):
    canvas.saveState()
    w, _ = A4
    canvas.setStrokeColor(colors.HexColor('#D7E0E5'))
    canvas.line(17*mm, 13*mm, w-17*mm, 13*mm)
    canvas.setFont('Helvetica', 7)
    canvas.setFillColor(MUTED)
    canvas.drawString(17*mm, 8.5*mm, 'AL58 · Unit II · Flood Risk Research Design')
    canvas.drawRightString(w-17*mm, 8.5*mm, f'Page {doc.page}')
    canvas.restoreState()

story = [P('AL58 · Research Methodology and Intellectual Property Rights', 'MainTitle'),
         P('UNIT II · RESEARCH DESIGN CASE STUDY WORKSHEET · COMPLETED', 'Sub'),
         P('<b>Study:</b> Machine Learning-Based Flood Risk Prediction Using Environmental and Hydrological Data', 'A'),
         P('<b>Evaluation scope:</b> CAMELS-IND v2.2; next-day high-flow onset; 144 coverage-eligible gauges across 14 basins. The full-data experiment compares XGBoost and fixed baselines under a future-year holdout (R1) and a combined future-year/held-out-basin regime (R3).', 'Note'),
         P('SECTION 1: SYSTEM VARIABLES', 'SectionBand'),
         P('Independent Variable(s) (IV)', 'Q'),
         P('<b>Primary factors varied:</b> evaluation regime (R1 future-year vs. R3 future-year plus basin held out); prediction system (XGBoost, gauge-month climatology, persistence, rainfall rule); model settings selected in validation (XGBoost hyperparameters and calibration choice). The saved full-data experiment uses 12 candidate XGBoost configurations. Label definition (q95), F3 feature set, task (onset), fitting period and operating policy are held fixed within the main comparison.', 'A'),
         P('Dependent Variable(s) (DV)', 'Q'),
         P('Held-out average precision (PR-AUC; primary threshold-free outcome), recall, precision, false-negative rate, F1/Macro-F1 and Brier score. Also record true/false positives and negatives, sample/event counts and per-basin/season metrics. Test set: R1 n=168,313 with 2,002 positive rows; R3 n=5,512 with 105 positives.', 'A'),
         P('Extraneous Variables', 'Q'),
         P('Hydro-meteorological year and season; basin hydrology, reservoir regulation, catchment size, gauge coverage and missingness; class prevalence; measurement/reanalysis error; spatial dependence among nested gauges; weather product availability/latency; event clustering; hardware/runtime and stochastic learner variation. These can change apparent skill independently of model settings.', 'A'),
         P('Confounded Variables and Safeguards', 'Q'),
         P('Use the same gauge eligibility rules, q95 reference thresholds, feature set, label definition, preprocessing, tuning rule and metric code for paired comparisons wherever the test populations overlap. Keep gauge IDs/coordinates and future-derived signatures out of the main feature set. Reserve 1980-1989 for threshold definition only; purge at least 31 days at period boundaries; keep complete basins out of training in R3. Tune/calibrate on validation only and freeze the test evaluation. Report that R1 and R3 test populations differ, so their score difference is descriptive and may reflect both time and basin composition.', 'A'),
         P('SECTION 2: RESEARCH HYPOTHESES', 'SectionBand'),
         P('Statistical comparison unit: paired basin-year/event blocks where a common test population is available. Define the difference as PR-AUC(R1) minus PR-AUC(R3) on a prespecified comparable set; estimate uncertainty by resampling basins, years or events, not individual rows. The existing R1/R3 test sets are not paired, so their current difference is descriptive only.', 'Note'),
         P('Null Hypothesis (H0)', 'Q'),
         P('For the prespecified comparable evaluation population, the expected difference in XGBoost average precision between temporal and combined temporal-geographic holdout is zero.', 'A'),
         P('Alternative Hypothesis (H1)', 'Q'),
         P('For the prespecified comparable evaluation population, expected XGBoost average precision differs between temporal and combined temporal-geographic holdout (the difference is not zero).', 'A'),
         P('Directional Hypothesis', 'Q'),
         P('H1a: XGBoost PR-AUC will be higher under the future-year temporal holdout than under the combined future-year and held-out-basin evaluation, reflecting added geographic transfer difficulty.', 'A'),
         P('Non-Directional Hypothesis', 'Q'),
         P('H1b: The relative ranking of models/baselines will differ across evaluation regimes; at least one pairwise ranking will reverse between R1 and R3. This requires comparable runs for each model in both regimes.', 'A'),
         PageBreak(),
         P('AL58 · UNIT II · EXPERIMENTAL DESIGN AND DECISION', 'Sub'),
         P('SECTION 3: GROUPS, TREATMENTS & CORE PRINCIPLES', 'SectionBand')]

story += Q('Control Group',
    'Reference systems are gauge-month climatology, persistence and a 3-day rainfall-threshold rule. The primary reference condition for the transfer question is XGBoost evaluated on R1 (future years in represented basins). These are benchmark/control conditions, not randomly assigned human participants.')
story += Q('Experimental Group',
    'XGBoost evaluated under R3, where the test basin is excluded from model fitting and the test years are later than the training years. In the current full-data run, basin 17 is held out for testing and basin 08 is used for validation. The temporal R1 model provides the transfer reference.')
story += Q('Control Principle Application',
    'Apply identical q95 thresholds, onset eligibility, F3 feature construction, date-gap handling, 31-day purges, training-only imputation, tuning/calibration rules, 80%-target-recall policy and metric definitions within each regime. Thresholds use each gauge’s 1980-1989 history; no reference row is scored. Disclose when a comparison uses different test basins or dates. Current R1 and R3 results do not isolate a causal regime effect because test populations differ.')
story += Q('Randomization Strategy',
    'No users or real-world systems are randomly allocated. In diagnostic R0, whole gauge-year blocks are randomly assigned to train/validation/test, with boundary trimming and removal of events that cross splits. R1 and R3 use fixed chronological/basin assignments to preserve the intended prospective and geographic holdouts. Candidate configurations use a fixed random seed.')
story += Q('Replication Strategy',
    'Executed full-data study: one seed, one temporal test, and one combined test basin; 12 XGBoost candidates are searched on validation data. Planned confirmatory replication: at least 3 fixed seeds and rotating held-out basin folds, with event/year/basin-block uncertainty intervals. Candidate search count is tuning, not independent replication. Do not call the current single-fold result statistically significant.')

story += [P('SECTION 4: EXPERIMENTAL DESIGN IMPLEMENTATION', 'SectionBand'),
          P('<b>Selected: D. Multi-Factor Design (Factorial Design), used as a structured model-comparison design.</b> Factors are evaluation regime (R1/R3) and prediction system (XGBoost and common baselines); candidate XGBoost configuration is selected only in validation. Feature set and q95 onset task are held fixed in the primary analysis. The executed full-data run covers XGBoost and baselines in R1/R3; balanced model-by-regime comparisons, feature/threshold ablations and rotated basin folds remain planned extensions. This is a retrospective observational benchmark, not a randomized causal experiment.', 'A'),
          P('SECTION 5: CONCLUSION & DECISION', 'SectionBand'),
          P('Primary Result / Interaction Observed', 'Q'),
          P('On held-out data, XGBoost R1 achieved PR-AUC 0.3131, recall 0.7153 and precision 0.1773 (n=168,313; 2,002 positives). R3 achieved PR-AUC 0.1917, recall 0.4000 and precision 0.2819 (n=5,512; 105 positives). The observed PR-AUC gap is 0.1214 in favour of R1, but this comparison is descriptive: the test sets differ in basin composition, size and period, and only one seed/fold was run. No formal interaction or significance claim is supported.', 'A'),
          P('Hypothesis Verdict', 'Q'),
          P('The direction of H1a is descriptively consistent with the observed scores. H0 is not rejected because a comparable paired test and repeated basin/seed uncertainty analysis have not been completed. H1b is undetermined: the full-data run does not include all model families in both regimes. These results do not establish statistical significance.', 'A'),
          P('Final System / Design Recommendation', 'Q'),
          P('Keep the temporal R1 XGBoost as the selected research model for supported, historically gauged stations, and present the R3 result as a transfer limitation. Before making a generalisation claim, run repeated seeds and rotating basin holdouts with the same baselines, report paired block-level uncertainty and subgroup failures, and confirm real-time input availability. The model predicts discharge-threshold exceedance, not inundation, and is an academic prototype rather than a safety warning system.', 'A'),
          Spacer(1, 1.5*mm),
          P('<b>Source of measured values:</b> saved full-data experiment artifacts in artifacts/trained_full/metrics.csv and split_inventory.csv. Figures are shown exactly as measured; no synthetic results were added.', 'Note')]

OUT.parent.mkdir(parents=True, exist_ok=True)
doc = SimpleDocTemplate(str(OUT), pagesize=A4, rightMargin=16*mm, leftMargin=16*mm,
                        topMargin=13*mm, bottomMargin=16*mm,
                        title='AL58 Unit II Flood Risk Worksheet Completed', author='Flood Risk Prediction Project Team')
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUT.resolve())
