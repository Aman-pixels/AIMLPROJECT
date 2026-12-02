"""Create a readable, project-specific response to the supplied AL58 worksheet."""
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether

OUT = Path('output/pdf/AL58_Unit_1_Flood_Risk_Worksheet_Completed.pdf')
NAVY = colors.HexColor('#18334B')
TEAL = colors.HexColor('#087F75')
PALE = colors.HexColor('#EDF5F5')
INK = colors.HexColor('#253746')
MUTED = colors.HexColor('#5E7180')
GOLD = colors.HexColor('#B17835')

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='TitleCustom', parent=styles['Title'], fontName='Helvetica-Bold', fontSize=19,
                          leading=23, textColor=NAVY, alignment=TA_CENTER, spaceAfter=3*mm))
styles.add(ParagraphStyle(name='Subtitle', parent=styles['Normal'], fontName='Helvetica', fontSize=9,
                          leading=12, textColor=MUTED, alignment=TA_CENTER, spaceAfter=6*mm))
styles.add(ParagraphStyle(name='Section', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=11.3,
                          leading=14, textColor=colors.white, backColor=NAVY, borderPadding=(6,8,6,8),
                          spaceBefore=3*mm, spaceAfter=2.5*mm, keepWithNext=True))
styles.add(ParagraphStyle(name='Question', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=9,
                          leading=10.3, textColor=TEAL, spaceBefore=1.2*mm, spaceAfter=.4*mm, keepWithNext=True))
styles.add(ParagraphStyle(name='BodyCustom', parent=styles['BodyText'], fontName='Helvetica', fontSize=7.7,
                          leading=8.7, textColor=INK, spaceAfter=.45*mm))
styles.add(ParagraphStyle(name='Small', parent=styles['BodyText'], fontName='Helvetica', fontSize=6.8,
                          leading=7.7, textColor=MUTED, spaceAfter=.3*mm))
styles.add(ParagraphStyle(name='Choice', parent=styles['BodyText'], fontName='Helvetica', fontSize=8.4,
                          leading=9.8, textColor=INK, leftIndent=3*mm, spaceAfter=.6*mm))


def p(text, style='BodyCustom'):
    return Paragraph(text, styles[style])


def answer(question, text):
    return [p(question, 'Question'), p(text)]


def footer(canvas, doc):
    canvas.saveState()
    w, h = A4
    canvas.setStrokeColor(colors.HexColor('#D7E0E5'))
    canvas.line(18*mm, 14*mm, w-18*mm, 14*mm)
    canvas.setFont('Helvetica', 7.2)
    canvas.setFillColor(MUTED)
    canvas.drawString(18*mm, 9.5*mm, 'AL58 · Unit I · Flood Risk Prediction Research Proposal')
    canvas.drawRightString(w-18*mm, 9.5*mm, f'Page {doc.page}')
    canvas.restoreState()


story = [p('AL58 · Research Methodology and Intellectual Property Rights', 'TitleCustom'),
         p('UNIT I · RESEARCH PROPOSAL & LITERATURE SCOPING WORKSHEET · COMPLETED', 'Subtitle'),
         p('<b>Project:</b> Machine Learning-Based Flood Risk Prediction Using Environmental and Hydrological Data', 'BodyCustom'),
          p('<b>Study basis:</b> CAMELS-IND v2.2; next-day high-flow onset; 144 coverage-eligible gauges across 14 Peninsular Indian basins. The temporal model achieved PR-AUC 0.313, recall 0.715 and precision 0.177 on 168,313 future-year test examples. Combined held-out-basin/future-time PR-AUC was 0.192 with recall 0.400 on 5,512 examples. These are measured results, not operational warning performance.', 'Small'),
         p('SECTION 1: RESEARCH CONCEPTUALIZATION & OBJECTIVES', 'Section'),
         p('Primary Research Objective', 'Question'),
         p('<b>Selected:</b> Gain new insights into a phenomenon.', 'Choice'),
         p('The study measures how reported flood-risk prediction skill changes under event-grouped, future-year, basin-held-out and combined holdouts, while auditing prediction-time features and leakage. It does not test a causal relationship.', 'BodyCustom'),
         p('Research Classification', 'Question'),
         p('<b>Approach: Analytical.</b> Compares models and evaluates prespecified hypotheses across structured time and basin partitions.', 'Choice'),
         p('<b>Application: Applied (action-oriented).</b> Builds an academic next-day catchment-risk prototype and evaluates its limitations.', 'Choice'),
         p('<b>Data type: Quantitative.</b> Daily rainfall, temperature, humidity, soil moisture, discharge, labels and performance metrics.', 'Choice'),
         p('<b>Method: Empirical.</b> Uses observed historical hydro-meteorological records and reproducible model experiments.', 'Choice'),
         p('SECTION 2: ETHICAL COMPLIANCE & INTEGRITY SCOPING', 'Section')]

story += answer('Ethical Principles to Maintain',
    'Use the provider dataset for academic research with clear attribution; preserve units, dates, missingness and provenance; keep train, validation and test roles distinct; fit thresholds, preprocessing, tuning, calibration and decision bands without test data; report uncertainty, false alarms, missed events and weak geographic transfer. Describe discharge exceedance as a high-flow proxy, not inundation. Do not present the prototype as an emergency warning service. The proposal identifies Prof. Uzma Sulthan as faculty guide; team members Aman Kundal, Ajay and Nithin Sudhagar share review and reporting duties.')
story += answer('Misconduct Prevention Plan',
    '<b>Fabrication:</b> Train only on documented CAMELS-IND observations. Keep the source archive checksum, data-processing code, downloaded version, coverage and missingness records. Label illustrative or demonstration inputs explicitly; never count them as measured outcomes.<br/><br/>'
    '<b>Falsification:</b> Freeze splits and decision thresholds before test scoring. Retain manifests, seeds, split assignments, saved predictions and model hashes. Report all tested regimes and negative findings, include confusion counts and per-basin results, and do not hide failed or low-performing basins.<br/><br/>'
    '<b>Plagiarism:</b> Cite datasets and publications in IEEE style, distinguish paraphrase from quotation, maintain a reference list and check the final report using the institute-approved similarity tool. The exact tool should be confirmed with the faculty guide; none is claimed as already used.')

story += [PageBreak(), p('AL58 · UNIT I · LITERATURE SCOPING AND ATTRIBUTION', 'Subtitle'),
          p('SECTION 3: LITERATURE REVIEW & PRIOR ART SYNTHESIS', 'Section')]
story += answer('Bibliographic Databases Used',
    'The project proposal provides a preliminary reference list, but it does not record a reproducible database search, query strings or search dates. No completed database search is claimed here. For the systematic scoping update, search Google Scholar, IEEE Xplore and Web of Science (or Scopus if institutionally available), then verify records against DOI/publisher pages and the CAMELS-IND dataset record. Log the date, query, years, inclusion criteria and screening decisions before describing this list as “used.”')
story += answer('Existing Knowledge State',
    'Published hydrological machine-learning work shows that models trained across catchments can predict streamflow in basins without calibration data; global AI forecasting research also reports promising extreme-flow performance. CAMELS-IND provides daily meteorological forcings, observed discharge and catchment attributes for Peninsular Indian basins. These findings motivate transfer evaluation, but do not establish that one tabular classifier or split protocol will work best for the present next-day onset task.')
story += answer('Identified Shortcoming / Inconsistency',
    'Hydrological records are autocorrelated across days and related across neighbouring or nested basins. Random row splits can therefore place near-duplicate conditions on both sides of evaluation and overstate future or geographic performance. Prior studies use different hazards, labels, data resolutions, baselines and metrics, so their scores are not directly comparable. The proposed India-specific literature gap remains a working gap until the systematic search is complete; novelty is not asserted.')
story += answer('New Knowledge Contribution',
    'Quantify how temporal and geographic evaluation design changes next-day high-flow-onset skill on a common set of Indian catchments. The implemented study uses 1980–1989 gauge history only to establish gauge-specific thresholds, then tests future years and a basin omitted from model fitting. It reports class-imbalance-aware metrics and documents how a validation-selected XGBoost model compares with climatology, persistence and a rainfall rule.')
story += answer('Critical Assessment',
    'Transfer skill decreases for the combined held-out-basin/future-time test relative to the future-year test (PR-AUC 0.192 versus 0.313; recall 0.400 versus 0.715). Precision is 0.177 in the temporal test, so many alarms are false positives. The test basins represent a limited sample, and the threshold requires historical flow at each gauge. Thus this evaluation is historically gauged transfer rather than a truly ungauged forecast. Daily reanalysis latency and high-flow label validity against inundation are unresolved.')
story += answer('Creative Extension',
    'Extend the study with rotating basin-held-out folds and repeated seeds; compare q95 and q99 labels, onset versus all-days tasks, meteorology-only versus flow-informed feature sets, and calibration methods. Add a timestamped archive of weather forecasts to test a genuinely operational input cut-off. Where licensing permits, validate discharge-exceedance events against observed inundation records. Treat each extension as a new preregistered evaluation, not an opportunity to retune on the existing test set.')

story += [p('SECTION 4: CITATIONS, ATTRIBUTION & KNOWLEDGE FLOW', 'Section'),
          p('Impact of Search Attributes', 'Question')]
story += answer('Title Strategy',
    'Leakage-Resistant Evaluation of Next-Day River High-Flow Risk Across Time and Indian Catchment Basins')
story += answer('Key Search Keywords',
    'river flood prediction; high-flow onset; hydrological machine learning; temporal validation; spatial cross-validation')
story += answer('Citation Style',
    'IEEE numbered references, consistent with the project proposal and computer-science reporting.')
story += answer('Funding Agencies / Grants to Acknowledge',
    'No project-specific grant or funding agency is identified in the supplied proposal. Acknowledge institutional or computing support only after confirming the exact facility or grant with the team and faculty guide. CAMELS-IND research use requires dataset and original-source attribution under the provider terms.')
story += answer('Technical / Peer Contributions',
    'Faculty guide: Prof. Uzma Sulthan, M. S. Ramaiah Institute of Technology. Project team: Aman Kundal (coordination, data and literature); Ajay (data preparation and evaluation pipeline); Nithin Sudhagar (metrics, dashboard and figures). Dataset: Nikunj K. Mangukiya and coauthors, with original observations and forcings from India-WRIS/CWC/NWIC, IMD and IMDAA. Confirm final author and contributor roles with the team before submission.')

story += [Spacer(1, 2*mm), p('<b>Key references for this scoping worksheet</b>', 'Question'),
          p('[1] N. K. Mangukiya et al., “CAMELS-IND: hydrometeorological time series and catchment attributes for 228 catchments in Peninsular India,” <i>Earth System Science Data</i>, vol. 17, pp. 461-491, 2025, doi: 10.5194/essd-17-461-2025. [2] G. Nearing et al., “Global prediction of extreme floods in ungauged watersheds,” <i>Nature</i>, vol. 627, pp. 559-563, 2024, doi: 10.1038/s41586-024-07145-1. [3] D. R. Roberts et al., “Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure,” <i>Ecography</i>, vol. 40, pp. 913-929, 2017, doi: 10.1111/ecog.02881. [4] A. Mosavi, P. Ozturk, and K.-W. Chau, “Flood prediction using machine learning models: Literature review,” <i>Water</i>, vol. 10, no. 11, art. 1536, 2018, doi: 10.3390/w10111536.', 'Small'),
          p('<b>Items to confirm before submission:</b> actual literature databases and search dates; institutional similarity-check tool; any grant or lab support; final contributor roles. These fields are called out because the proposal does not establish them.', 'Small')]

OUT.parent.mkdir(parents=True, exist_ok=True)
doc = SimpleDocTemplate(str(OUT), pagesize=A4, rightMargin=16*mm, leftMargin=16*mm,
                        topMargin=13*mm, bottomMargin=16*mm, title='AL58 Unit I Flood Risk Worksheet Completed',
                        author='Flood Risk Prediction Project Team')
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUT.resolve())
