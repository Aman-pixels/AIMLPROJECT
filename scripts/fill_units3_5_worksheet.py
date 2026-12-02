"""Create completed AL58 Units III–V worksheet responses."""
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, KeepTogether

OUT = Path('output/pdf/AL58_Units_III_IV_V_Worksheets_Completed.pdf')
NAVY = colors.HexColor('#18334B')
TEAL = colors.HexColor('#087F75')
INK = colors.HexColor('#253746')
MUTED = colors.HexColor('#5E7180')
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='MainTitle', parent=styles['Title'], fontName='Helvetica-Bold', fontSize=17,
    leading=20, textColor=NAVY, alignment=TA_CENTER, spaceAfter=2*mm))
styles.add(ParagraphStyle(name='Sub', parent=styles['Normal'], fontName='Helvetica', fontSize=8,
    leading=10, textColor=MUTED, alignment=TA_CENTER, spaceAfter=3*mm))
styles.add(ParagraphStyle(name='Unit', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=13,
    leading=16, textColor=NAVY, spaceAfter=2*mm))
styles.add(ParagraphStyle(name='SectionBand', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=9.5,
    leading=12, textColor=colors.white, backColor=NAVY, borderPadding=(4,6,4,6), spaceBefore=1.5*mm,
    spaceAfter=1*mm, keepWithNext=True))
styles.add(ParagraphStyle(name='Q', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=7.7,
    leading=9.2, textColor=TEAL, spaceBefore=1.1*mm, spaceAfter=.25*mm, keepWithNext=True))
styles.add(ParagraphStyle(name='A', parent=styles['BodyText'], fontName='Helvetica', fontSize=7.35,
    leading=8.7, textColor=INK, spaceAfter=.55*mm))
styles.add(ParagraphStyle(name='Note', parent=styles['BodyText'], fontName='Helvetica', fontSize=6.8,
    leading=8, textColor=MUTED, spaceAfter=.5*mm))
styles.add(ParagraphStyle(name='Ref', parent=styles['BodyText'], fontName='Helvetica', fontSize=6.55,
    leading=7.8, textColor=INK, spaceAfter=1*mm, splitLongWords=1))

def P(s, style='A'):
    return Paragraph(s, styles[style])

def Q(q, a):
    return [KeepTogether([P(q, 'Q'), P(a)])]

def footer(canvas, doc):
    canvas.saveState()
    w, _ = A4
    canvas.setStrokeColor(colors.HexColor('#D7E0E5'))
    canvas.line(16*mm, 12*mm, w-16*mm, 12*mm)
    canvas.setFont('Helvetica', 6.8)
    canvas.setFillColor(MUTED)
    canvas.drawString(16*mm, 7.5*mm, 'AL58 · Units III–V · Completed worksheet')
    canvas.drawRightString(w-16*mm, 7.5*mm, f'Page {doc.page}')
    canvas.restoreState()

story = [P('AL58 · Research Methodology and Intellectual Property Rights', 'MainTitle'),
         P('UNITS III, IV & V · WORKSHEETS · COMPLETED', 'Sub'),
         P('<b>How to read these responses:</b> Unit III answers the teaching-method case exactly as stated in the worksheet. Units IV and V answer their separate patent and portable-learning-device case studies. These are worksheet scenarios, not additional findings about the Flood Risk Prediction model.', 'Note'),
         P('UNIT III · DATA COLLECTION, SAMPLING DESIGN AND DATA ANALYSIS', 'Unit'),
         P('Case: Evaluate whether a new teaching method improves programming-course performance.', 'Note'),
         P('SECTION 1 · METHOD OF DATA COLLECTION', 'SectionBand')]
story += Q('Primary data collected directly from students; suitable method',
    'Administer the same short programming assessment before and after the teaching period; collect questionnaire responses on clarity, engagement and perceived learning; record attendance/participation using a consistent protocol. Use consented student-level records and coded IDs. The assessment is the direct measure of learning; questionnaires explain student experience.')
story += Q('Possible secondary data sources',
    'Existing course grades, prior programming-course results, attendance or learning-platform logs, previous cohorts’ assessment summaries, course outlines and relevant published studies. Use only records the institution permits the researcher to access.')
story += Q('Primary versus secondary data in this case',
    'Primary data are gathered for this study (new pre/post test scores and survey answers). Secondary data already exist for another administrative or research purpose (prior grades, historic attendance, earlier cohorts’ results and published research).')
story += Q('Appropriate data-collection instrument and justification',
    'Use a standardized, short programming test as the primary outcome instrument, with a brief questionnaire as a secondary instrument. A test directly samples the skill the intervention is intended to improve; a questionnaire alone measures perceptions, not demonstrated programming performance. Keep difficulty and scoring rules comparable across groups and time.')
story += [P('SECTION 2 · SAMPLING DESIGN', 'SectionBand')]
story += Q('Target population and sampling unit',
    'Target population: all students enrolled in the specified programming course (or comparable sections) during the study term. Sampling unit: an individual eligible student; if allocation is by class section, the section is the assignment unit while students remain the measurement units.')
story += Q('Suitable sampling procedure',
    'Invite all eligible sections, then use stratified random sampling of students within section and baseline-skill bands if a sample is needed. If the teaching method is assigned, randomly assign enough sections to intervention and usual-teaching groups; cluster assignment reduces contamination from students sharing materials. Analyze with clustering in mind.')
story += Q('Characteristics of a good sample',
    'Adequate size based on a prospective power calculation; represents the enrolled population and range of prior skill; includes both study groups; has comparable measurement and follow-up; and has low, documented attrition. The sample should be large enough at the section level if sections are randomized.')
story += Q('Sample design and type',
    'Probability design: stratified random sampling by class section and baseline-skill category. Random sampling selects participants; random assignment to teaching methods is a separate design step. If all eligible students participate, use a census of the course cohort and report its limits for generalizing to other courses.')
story += Q('Two possible sources of sampling error or bias and mitigation',
    '<b>Volunteer/coverage bias:</b> students who opt in may differ from nonparticipants. Invite the entire eligible cohort, document nonresponse, and compare available aggregate characteristics. <b>Attrition bias:</b> withdrawals or missing post-tests may differ by group or performance. Track reasons, use reminders and identical follow-up, report missingness by group, and analyze by assigned group where appropriate.')
story += [PageBreak(), P('UNIT III · MEASUREMENT, TESTING AND DECISION', 'Unit'),
          P('SECTION 3 · MEASUREMENT AND SCALING TECHNIQUES', 'SectionBand')]
story += Q('Two variables and suitable scales',
    '<b>Teaching method received:</b> nominal (new method/usual method; categories have no numeric order). <b>Post-course programming assessment score:</b> interval, treated as a numeric score where equal point differences are meaningful; a score of zero does not necessarily mean absence of all programming ability. Baseline score can be measured on the same scale and used as a covariate.')
story += Q('Three questionnaire statements using an appropriate rating scale',
    'Use a five-point agreement scale (Strongly disagree / Disagree / Neither agree nor disagree / Agree / Strongly agree): <br/>1. “The learning activities helped me understand the programming concepts covered.”<br/>2. “I can solve programming problems similar to those practiced in this course.”<br/>3. “The instructions for course activities were clear.”')
story += Q('Why clear and unbiased questions matter',
    'Clear, single-idea wording reduces misunderstanding and inconsistent interpretation. Neutral wording avoids steering students toward favorable answers. Balanced response choices and consistent administration reduce measurement error and improve comparability between groups.')
story += [P('SECTION 4 · HYPOTHESIS TESTING AND ERRORS', 'SectionBand')]
story += Q('Null and alternative hypotheses',
    'Let μN and μU be the population mean post-test scores for the new-method and usual-teaching groups. <b>H₀:</b> μN = μU (no mean difference). <b>H₁:</b> μN &gt; μU (the new method improves the mean score). If the study is not preregistered as directional, use the two-sided alternative μN ≠ μU.')
story += Q('Type I error', 'Conclude that the new teaching method improves performance when, in truth, it does not (a false positive).')
story += Q('Type II error', 'Fail to detect an improvement when the new teaching method truly improves performance (a false negative).')
story += Q('Role of significance level',
    'Choose α in advance (commonly 0.05). It is the long-run Type I error rate of the decision procedure under its assumptions. If p &lt; α, reject H₀; this does not state the probability that H₀ is true or establish practical importance.')
story += [P('SECTION 5 · SELECTING THE STATISTICAL TEST', 'SectionBand')]
story += Q('Comparing mean scores of two independent groups',
    'Use Welch’s independent-samples t-test for the mean difference; it does not require equal group variances. If teaching is assigned by sections, use a multilevel/cluster-adjusted analysis or cluster-level inference rather than treating all students as independent.')
story += Q('Comparing proportions between two groups',
    'Use a two-proportion z-test when expected counts and independence assumptions are adequate; otherwise use Fisher’s exact test. For section-randomized data, account for clustering.')
story += Q('Situation for a Chi-square test',
    'Test whether teaching group is associated with pass/fail status (two categorical variables), provided expected cell counts are adequate and observations are independent. Use an exact method for sparse tables.')
story += Q('When One-Way ANOVA is preferable to multiple t-tests',
    'When comparing mean scores across three or more independent teaching groups, one-way ANOVA tests the overall mean difference while controlling the family-wise error better than repeatedly running unadjusted t-tests. Follow a significant omnibus test with appropriate multiplicity-adjusted comparisons.')
story += Q('ANCOVA purpose and a suitable covariate',
    'ANCOVA compares group outcome means while adjusting for a prespecified, related baseline measure, potentially improving precision and accounting for initial differences. Use the pre-course programming assessment score as a covariate; check model assumptions and retain the randomized group assignment in the analysis.')
story += [P('SECTION 6 · CONCLUSION AND DECISION', 'SectionBand')]
story += Q('Data supporting effectiveness',
    'A higher adjusted post-test mean for the new-method group, with a confidence interval showing a plausible positive effect and a magnitude that is educationally meaningful. Also report group sizes, baseline balance, missingness, assumptions, effect size and uncertainty; survey ratings are supporting context, not proof of skill gains.')
story += Q('Conclusion if p-value is below α',
    'Reject H₀ under the stated test assumptions and report evidence consistent with the prespecified improvement hypothesis. State the estimated effect and confidence interval; do not claim that the result is certainly true or necessarily important in practice.')
story += Q('One limitation',
    'Students in the same section may influence each other, and there may be too few sections to estimate teaching effects precisely. A single course/term also limits generalization. A larger, multi-section study with cluster-aware analysis would help.')

story += [PageBreak(), P('UNIT IV · INTELLECTUAL PROPERTY RIGHTS: PATENTS', 'Unit'),
          P('Case: University research team develops a possibly new low-cost water-quality monitoring device.', 'Note'),
          P('SECTION 1 · UNDERSTANDING INTELLECTUAL PROPERTY RIGHTS', 'SectionBand')]
story += Q('IPR in your own words',
    'Intellectual Property Rights are legal rights over qualifying creations and identifiers, such as inventions, designs, creative works and brands. They let owners control specified uses for a limited or renewable term, subject to statutory limits and public-interest exceptions.')
story += Q('Forms of IPR with examples',
    '<b>Patent:</b> a qualifying sensor mechanism. <b>Industrial design:</b> a device’s novel visual appearance. <b>Trademark:</b> the product name/logo. <b>Copyright:</b> original manuals, code or figures. <b>Trade secret:</b> confidential calibration know-how. <b>Geographical indication:</b> a region-linked product name such as registered Basmati in India.')
story += Q('Role of IPR in research, innovation and development',
    'IPR can create incentives to invest, disclose technical knowledge through patent publication, support licensing and collaboration, and help institutions translate research into products. It should be balanced with access, follow-on research, public funding obligations and fair recognition of contributors.')
story += Q('Why consider protection before public disclosure?',
    'Public disclosure can become prior art and jeopardize novelty, especially in jurisdictions without a broad grace period. Before a paper, poster, demo, thesis release or online post, confidentially document the invention, review ownership and funding terms, and obtain institutional technology-transfer advice. A patent application is not automatically warranted.')
story += [P('SECTION 2 · TRIPS AND THE PATENT COOPERATION TREATY', 'SectionBand')]
story += Q('TRIPS and its broad purpose',
    'The WTO Agreement on Trade-Related Aspects of Intellectual Property Rights (TRIPS) sets minimum standards for protection and enforcement of covered IP rights among WTO members, alongside procedures for dispute settlement. Countries implement those standards in their own laws.')
story += Q('How TRIPS relates to cross-border IP protection',
    'TRIPS promotes baseline standards and national treatment, but it does not create one worldwide patent, trademark or copyright registration. Protection and enforcement remain territorial and depend on each jurisdiction’s law and procedures.')
story += Q('What is the PCT?',
    'The Patent Cooperation Treaty is a WIPO-administered route for filing one international patent application that can preserve the option of seeking protection in multiple PCT contracting states, subject to later national-phase requirements.')
story += Q('PCT route versus a patent in one country',
    'A direct national filing is examined under that country’s law. The PCT provides an international filing date, search and preliminary written opinion, and time to decide where to enter national phase; national patent offices still decide whether to grant. The PCT does not issue an “international patent.”')
story += Q('How PCT may assist a multi-country applicant',
    'One coordinated application can defer many country-specific filings and associated costs while the team reviews the search report and evaluates markets. The team must later enter selected national phases, translate/pay local fees, and satisfy national rules. An Indian resident should consult the Indian foreign-filing permission rules (including Patents Act section 39) before filing abroad first.')
story += [PageBreak(), P('UNIT IV · PATENT PRINCIPLES AND THE CASE STUDY', 'Unit'),
          P('SECTION 3 · PATENTS: HISTORY, PRINCIPLES AND APPLICATION', 'SectionBand')]
story += Q('Brief development of patent systems in India and globally',
    'Patent statutes developed in Europe over several centuries; the 1883 Paris Convention established an international framework including priority rights, and the 1970 Patent Cooperation Treaty later streamlined international filing. In India, the first patent statute dates to 1856; the Patents Act, 1970 replaced earlier laws and was materially amended in 1999, 2002 and 2005 to align with TRIPS obligations, including product patents across technology fields.')
story += Q('Basic principles underlying patent protection',
    'A patent is a territorial, time-limited exclusive right granted in exchange for public disclosure of an invention. The claims define scope. A patent does not automatically authorize manufacture or use; other rights, approvals and third-party patents may still apply. In India the ordinary term is 20 years from filing, subject to statutory requirements and maintenance fees.')
story += Q('Main types of Indian patent applications',
    'Common categories include ordinary, convention, PCT national-phase, divisional and patent-of-addition applications. A provisional or complete specification describes the invention; these are specification stages/forms rather than separate categories equivalent to the foregoing. A complete specification must follow a provisional within 12 months.')
story += Q('Major steps from filing to grant in India',
    'Prepare and file the application/specification, drawings and forms; publication generally follows the prescribed period (or may be requested early); file a request for examination under applicable rules; respond to the examination report and attend a hearing if required; address any pre-grant opposition; meet grant conditions; then maintain the granted patent with renewal fees. Exact forms and deadlines can change, so verify current IP India rules for a real filing.')
story += Q('Information and documents to prepare',
    'Invention title and technical field; problem and prior-art search; detailed description, embodiments and best method; drawings/flow diagrams; clear claims and abstract; inventor/applicant identities, addresses and assignments; priority/foreign filing details; proof of right and institutional/funding disclosures; required forms, declarations and fees. Record who contributed to the inventive concept, not merely who helped build or test.')
story += [P('SECTION 4 · PATENTABILITY AND NON-PATENTABLE INVENTIONS', 'SectionBand')]
story += Q('Essential patentability requirements',
    'The claimed invention must be novel, involve an inventive step (technical advance or economic significance and non-obviousness to a skilled person), and be capable of industrial application. It must also fall within patentable subject matter and avoid exclusions under the Patents Act, including sections 3 and 4.')
story += Q('Apply novelty, inventive step and industrial applicability to the device',
    'The team must search patents, papers, products, theses, conference materials and other public disclosures before filing. Novelty asks whether every claimed feature is already disclosed in prior art. Inventive step asks whether the claimed combination is non-obvious, not merely a routine sensor substitution. Industrial applicability asks whether it can be made or used in an industry. The prompt alone does not establish any of these; the device’s technical details and prior art are needed.')
story += Q('Meaning of a non-patentable invention',
    'It is subject matter that fails patentability requirements or is excluded by statute, even if it is useful or commercially attractive.')
story += Q('Examples of Indian exclusions',
    'Examples under section 3 include a mere discovery of a scientific principle or naturally occurring substance; a mere new use of a known substance; a mere arrangement of known devices; a method of agriculture or horticulture; a method of medical treatment; plants/animals (subject to statutory exceptions); a mathematical method, business method, algorithm or computer program per se; and traditional knowledge or mere aggregation of known properties. Section 4 excludes inventions relating to atomic energy. The exact claim and statutory wording control.')
story += Q('Why mere discovery or obvious modification is insufficient',
    'Patent law rewards a qualifying technical contribution, not recognition of what already exists in nature or routine changes a skilled person would make. Prior art and the claimed advance determine whether novelty and inventive step are present.')
story += [PageBreak(), P('UNIT IV · BASMATI CASE AND RECOMMENDATION', 'Unit'),
          P('SECTION 5 · CASE STUDY: BASMATI RICE PATENT', 'SectionBand')]
story += Q('Case summary and central IP issue',
    'RiceTec received US Patent 5,663,484 in 1997 for “Basmati rice lines and grains,” covering specified rice lines and related selection methods with Basmati-like traits. India’s APEDA challenged claims, arguing that claims to grain characteristics were supported by existing Basmati knowledge and varieties. Claims were narrowed during re-examination; the patent was not a patent over all Basmati rice. The central issue was whether the particular claims were novel and inventive in light of prior art, alongside concerns about commercial appropriation of a culturally and geographically associated name.')
story += Q('Concerns about traditional knowledge and geographical identity',
    'Communities and producers feared that familiar traits and accumulated breeding knowledge could be claimed without adequate recognition or benefit sharing, and that “Basmati” could be used in ways that mislead consumers about origin. A patent over a defined invention and protection of a geographical indication are distinct legal tools; a GI protects qualifying origin-linked product identity, not a general patent monopoly over a crop.')
story += Q('Role of prior knowledge/evidence in challenging a patent',
    'Dated publications, agricultural records, seed descriptions, technical literature, archived documents and evidence of public use can show that a claimed feature was already known or obvious. APEDA’s challenge illustrates why organized prior-art documentation matters. Evidence must be relevant to the exact claims and admissible under the examining office’s rules.')
story += Q('Lessons for researchers and institutions',
    'Document provenance and community contributions; consult traditional-knowledge holders and relevant registries/databases; obtain consent and follow access-and-benefit-sharing rules where applicable; distinguish a genuinely new technical contribution from known biological material; and file evidence-backed, narrowly drafted claims before disclosure. Recognize GI and other community rights separately from patents.')
story += [P('SECTION 6 · APPLICATION AND REFLECTION', 'SectionBand')]
story += Q('Possible inventors and institutional stakeholders',
    'Inventors are individuals who contributed to the inventive concept of the device’s claimed features (for example, a novel sampling or sensor arrangement), to be determined from contribution records. Stakeholders may include the university, technology-transfer/IP office, funding agency, laboratory, collaborators, industry partners, ethics/safety personnel and any community or data provider. Employment, funding and collaboration agreements determine ownership; the institution is not automatically an inventor.')
story += Q('Three actions before publishing or presenting',
    '1. Pause non-confidential disclosure and notify the university technology-transfer office. 2. Preserve dated notebooks, prototype versions, test results, contributor roles, funding and agreement records; conduct a prior-art and ownership review. 3. Assess patentability and target markets, then decide whether to file a sufficiently complete application before publication; use confidentiality agreements for necessary discussions.')
story += Q('Should patent protection be explored?',
    'Yes—explore it promptly and confidentially because the team believes the device may be new and plans to publish. A preliminary novelty, inventive-step, freedom-to-operate and commercial-value review should precede a filing decision. A patent is not guaranteed: the worksheet provides no device specifications or prior-art search, so patentability cannot be concluded from the scenario alone.')

story += [PageBreak(), P('UNIT V · DESIGNS, TRADEMARKS AND COPYRIGHTS', 'Unit'),
          P('Case: Start-up’s portable learning device, brand and original software/content.', 'Note'),
          P('SECTION 1 · INDUSTRIAL DESIGNS', 'SectionBand')]
story += Q('What is an industrial design?',
    'In India, a design concerns features of shape, configuration, pattern, ornament or composition of lines/colours applied to an article by an industrial process, judged solely by the eye in the finished article. It protects visual appearance, not the technical principle or mode of construction.')
story += Q('Device features that may qualify',
    'The distinctive external shape, casing contours, arrangement of visible buttons, surface pattern, ornamentation and visual colour/line composition may qualify if new/original and not purely functional. The precise drawings and article classification matter.')
story += Q('Essential requirements for registration',
    'The design should be new or original, not previously published or used anywhere before filing, significantly distinguishable from known designs or combinations, applied to an article, and not contrary to public order/morality. Functional construction and a trademark or artistic work as such are not protected as registered designs.')
story += Q('Indian design-registration procedure',
    'Search prior designs; identify proprietor and correct Locarno class; file Form 1 with prescribed fee and clear representations/views of the article; respond to formal/substantive examination objections; secure acceptance and registration; monitor publication and renew when due. Initial term is 10 years, extendable once by five years. Keep the design confidential until filing because prior publication may defeat novelty.')
story += Q('Appearance protection versus technical function',
    'Design registration covers the visual features of the product. A technical mechanism or functional innovation may require a patent if it meets patentability requirements; functional shape is not monopolized through design registration. The same product can have separate visual and technical aspects.')
story += [P('SECTION 2 · TRADEMARKS', 'SectionBand')]
story += Q('Trademark and possible elements',
    'A trademark is a sign capable of distinguishing one enterprise’s goods or services from others. The start-up’s distinctive brand name and logo are candidates; a slogan or distinctive packaging may also qualify if used as a source identifier and registrable.')
story += Q('Characteristics of a registrable trademark',
    'It should be distinctive, capable of graphical representation/being represented as required, and not barred by absolute or relative grounds. Avoid generic/descriptive terms without acquired distinctiveness, deceptive or offensive matter, prohibited emblems, and marks confusingly similar to earlier rights for related goods/services.')
story += Q('Trademark registration steps',
    'Search for earlier marks; identify applicant and relevant Nice class(es); file Form TM-A with mark and goods/services details; respond to examination objections/hearing if needed; publication in the Trade Marks Journal; allow the statutory opposition period; if unopposed or opposition is resolved in the applicant’s favour, registration issues. Registration lasts 10 years and can be renewed repeatedly.')
story += Q('Rights of registered proprietor',
    'The registered proprietor obtains the exclusive right to use the mark for registered goods/services and to seek relief for infringement, subject to statutory limitations, honest concurrent use, prior rights and other defences. Registration is territorial and should be maintained/renewed.')
story += [PageBreak(), P('UNIT V · TRADEMARKS, COPYRIGHT AND COMPARISON', 'Unit'),
          P('SECTION 2 · TRADEMARKS (CONTINUED)', 'SectionBand')]
story += Q('Example of trademark infringement',
    'If a competitor sells similar learning devices under a name and logo close enough to the start-up’s registered mark to cause likely consumer confusion, it may infringe. Similarity, goods/services, channels, customer attention, reputation and any defences must be assessed; mere resemblance alone does not decide liability.')
story += Q('Possible trademark reliefs',
    'Civil relief may include interim/permanent injunction, damages or account of profits, and delivery-up/destruction of infringing labels or goods, subject to the Trade Marks Act and court discretion. Preserve evidence and consult counsel before sending notices or filing suit.')
story += [P('SECTION 3 · COPYRIGHTS', 'SectionBand')]
story += Q('Copyright and qualifying works',
    'Copyright protects original expression fixed in eligible works; it does not protect abstract ideas, systems, methods or facts. The device’s original software code is a literary work; instructional text is literary; original illustrations are artistic works. Copyright in code does not grant a patent over the underlying function.')
story += Q('Main characteristics of copyright protection',
    'Protection generally arises automatically when an original work is created and fixed; registration is optional and can help as evidence. The owner and term depend on the work, authorship, employment/commission and assignments. Copyright is territorial under national law and subject to statutory exceptions; preserve dated source files and author/ownership records.')
story += Q('Rights of a copyright owner',
    'Depending on the work, exclusive rights include reproducing it, issuing copies, communicating it to the public, adapting or translating it, and making specified derivative works. Computer-program owners also have statutory commercial rental rights. Authors may have moral rights under section 57.')
story += Q('Indian copyright-registration procedure',
    'Apply to the Copyright Office in Form XIV for one work with the prescribed fee and particulars. Send the required notice/copy to concerned parties; the office observes the objection period (ordinarily 30 days under the Rules), examines the application and resolves objections before entering it in the Register. Check current forms and online procedure. Registration is not a prerequisite for copyright to exist.')
story += Q('What constitutes infringement? Two examples',
    'Unauthorized exercise of an owner’s exclusive rights, outside a licence or statutory exception, may infringe. Examples: copying substantial original source code into a competing app; reproducing the start-up’s original diagrams/illustrations or instructional passages on a website without permission. Similar functionality or an independently written program is not automatically copyright infringement.')
story += Q('Possible copyright remedies',
    'Civil remedies include injunction, damages or account of profits, and recovery/seizure of infringing copies where applicable. The Act also contains criminal offences for knowing infringement. Assess licences, ownership, substantial similarity, permitted uses and evidence before proceeding.')
story += [PageBreak(), P('UNIT V · IP MAPPING, ENFORCEMENT AND PLAN', 'Unit'),
          P('SECTION 4 · COMPARATIVE IP PROTECTION', 'SectionBand')]
story += Q('Match assets to protection',
    '<b>Product appearance:</b> registered industrial design. <b>Brand identity:</b> trademark. <b>Software code:</b> copyright (and patent only if a qualifying technical invention, not software per se). <b>Instructional text and illustrations:</b> copyright.')
story += Q('What design, trademark and copyright each protect',
    'Design protects an article’s visual appearance; trademark protects signs that identify commercial source; copyright protects original expression such as code, text and artwork. Each has different subject matter, tests, duration, territorial scope and exceptions.')
story += Q('Can one product have multiple IPR protections?',
    'Yes. The portable device’s casing may have design protection, its name/logo trademark protection, and its code/manual/art copyright protection. A technical feature may separately be patentable. Rights can overlap only in their distinct protected subject matter; one registration does not substitute for the others.')
story += Q('Why identify and manage different IP assets?',
    'An IP inventory helps secure ownership and registrations, avoid disclosure or clearance mistakes, license assets, budget renewals, value the business and respond efficiently to copying. It also clarifies which features are protected and what evidence should be retained.')
story += [P('SECTION 5 · CASE STUDY AND APPLICATION', 'SectionBand')]
story += Q('Competitor launches a device with similar appearance',
    'Potential concern: infringement of a registered design if the competitor’s article embodies a design not substantially different from the registered design. Examine registration status and dates, representations/class, article, visual comparison, prior art, independent development and whether the allegedly copied features are solely functional. Preserve product samples and dated market evidence.')
story += Q('Competitor uses a confusingly similar brand/logo',
    'Potential trademark infringement if the start-up’s mark is registered and the competitor’s sign is identical/deceptively similar for related goods/services; passing off may be relevant even without registration if goodwill, misrepresentation and damage can be shown. Preserve marketplace evidence, check registrations/prior use, seek legal advice, and consider a proportionate notice, platform complaint or court action.')
story += Q('Website copies software code and illustrations',
    'Potential copyright infringement in original code and artwork, and possibly text if copied. Preserve the source and copied versions, establish authorship/ownership and licences, record URLs and dates, and consider a platform takedown request, negotiated licence, injunction and civil remedies. Check for open-source or third-party material in the code first.')
story += Q('Evidence to preserve for each situation',
    'Keep dated design certificates/representations and prototype photographs; trademark certificates, use and sales records, ads and consumer-confusion examples; original version-control history, source files, illustration drafts, author/assignment contracts and licences; dated screenshots, URLs, web captures and lawful product purchases; communications, invoices and chain-of-custody notes. Preserve originals and metadata.')
story += [P('SECTION 6 · CONCLUSION AND DECISION', 'SectionBand')]
story += Q('IPR protection plan for the portable learning device',
    'Before launch, maintain confidentiality and an asset/inventor/author register. <b>Design:</b> clear prior-art search and file Indian design application for eligible visual appearance before disclosure. <b>Trademark:</b> clear the name/logo, select goods/services classes, file and use consistently; monitor and renew. <b>Copyright:</b> maintain dated code/content records, secure employee/contractor assignments and third-party licences, use notices and register key works when helpful. Consider patent review only for a concrete technical invention; document decisions and budget monitoring/enforcement.')
story += Q('Two practical challenges',
    '<b>Registration:</b> earlier rights/prior publication or unclear ownership can block or delay applications. <b>Enforcement:</b> proving copying/confusion and the scope of a right may be costly, especially across online and cross-border markets. Good clearance, contracts and contemporaneous evidence reduce these risks.')
story += Q('One key learning',
    'A product is a bundle of different assets: identify each one early and match it to the right legal protection before public launch.')
story += [P('OFFICIAL REFERENCES USED FOR THE LEGAL SECTIONS', 'SectionBand'),
          P('Educational worksheet responses only. Statutes and official guidance govern; requirements can change and a real filing needs current jurisdiction-specific advice. The Basmati case is summarized narrowly: it concerned specific US patent claims, not a patent over all Basmati rice.', 'Note'),
          P('1. India Patents Act, 1970 and patent resources (IP India): <link href="https://ipindia.gov.in/pages/patents/the-patents-act-1970" color="#087F75">ipindia.gov.in · Patents Act</link>; <link href="https://ipindia.gov.in/basics-of-patents" color="#087F75">Basics of Patents</link>; <link href="https://www.ipindia.gov.in/page-content/filing-process-1" color="#087F75">Filing Process</link>.', 'Ref'),
          P('2. PCT (WIPO) and TRIPS (WTO): <link href="https://www.wipo.int/en/web/pct-system/faqs" color="#087F75">WIPO PCT FAQs</link>; <link href="https://pctlegal.wipo.int/eGuide/eqe/view-doc.xhtml?doc-code=pctip&amp;doc-lang=en&amp;doc-type=guide" color="#087F75">WIPO PCT Applicant’s Guide</link>; <link href="https://www.wto.org/english/tratop_e/trips_e/tripfq_e.htm" color="#087F75">WTO TRIPS FAQs</link>.', 'Ref'),
          P('3. Basmati: Government of India, Lok Sabha answer on APEDA challenge (22 Dec 2000), <link href="https://eparlib.sansad.in/bitstream/123456789/399179/1/16595.pdf" color="#087F75">eparlib.sansad.in · Patent of Basmati Rice</link>; US Patent 5,663,484 and re-examination record, <link href="https://patents.google.com/patent/US5663484A/en" color="#087F75">patents.google.com · US5663484A</link>.', 'Ref'),
          P('4. Designs: Designs Act, 2000 and official workflow, <link href="https://ipindia.gov.in/the-designs-act-2000" color="#087F75">IP India · Designs Act</link>; <link href="https://www.ipindia.gov.in/pages/designs/learn/design-application-workflow" color="#087F75">Design application workflow</link>.', 'Ref'),
          P('5. Trademarks: Trade Marks Act, 1999 and official filing guide, <link href="https://ipindia.gov.in/tm-act-1999" color="#087F75">IP India · Trade Marks Act</link>; <link href="https://ipindia.gov.in/application-workflow/trademark-filing-process" color="#087F75">Trademark filing process</link>.', 'Ref'),
          P('6. Copyright: Copyright Act, 1957 and Rules, <link href="https://copyright.gov.in/Copyright_Act_1957/chapter_iii.html" color="#087F75">Copyright Office · rights</link>; <link href="https://copyright.gov.in/Copyright_Act_1957/chapter_xi.html" color="#087F75">infringement</link>; <link href="https://copyright.gov.in/Copyright_Rules_2013/chapter_xiii.html" color="#087F75">registration procedure</link>.', 'Ref')]

OUT.parent.mkdir(parents=True, exist_ok=True)
doc = SimpleDocTemplate(str(OUT), pagesize=A4, rightMargin=15*mm, leftMargin=15*mm,
                        topMargin=12*mm, bottomMargin=15*mm,
                        title='AL58 Units III–V Worksheets Completed', author='Flood Risk Prediction Project')
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUT.resolve())
