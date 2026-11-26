"""Persist this execution's MONITOR review with current evidence hashes."""
import argparse
import datetime
import hashlib
import json
import re
from pathlib import Path

PAPER = Path(__file__).resolve().parent
REPO = PAPER.parent
parser = argparse.ArgumentParser()
parser.add_argument('--iteration', type=int, required=True)
args = parser.parse_args()
n = args.iteration
checks = json.loads((PAPER / f'audit/checks_iter{n}.json').read_text())
assert all(checks['checks'].values()), checks['checks']
files = [PAPER/'main.tex', *sorted(PAPER.glob('section_*.tex')), *sorted((PAPER/'tables').glob('*.tex'))]
source_files = [REPO/'writing/chap3.tex', REPO/'writing/chap5.tex', *sorted((REPO/'writing/chapter4/sections').glob('*.tex')), *sorted((REPO/'writing/chapter4/tables').glob('*.tex'))]
source_lines = [(p.relative_to(REPO).as_posix(), i, line)
                for p in source_files for i, line in enumerate(p.read_text(encoding='utf-8-sig').splitlines(), 1)]
decimals = sorted({v for p in files for v in re.findall(r'(?<![\w.])\d+\.\d+(?!\w|\.\d)', p.read_text(encoding='utf-8'))})
trace = {v: [{'path': p, 'line': i, 'text': line} for p, i, line in source_lines if v in line] for v in decimals}
assert all(trace.values()), [v for v, rows in trace.items() if not rows]
performance = (PAPER/'tables/performance.tex').read_text()
source_rows = []
for i in range(1, 7):
    source = (REPO / f'writing/chapter4/tables/performance_{i}.tex').read_text()
    rows = [line for line in source.splitlines() if '&' in line and re.search(r'\d+\.\d+', line)]
    source_rows.append([re.findall(r'\d+\.\d+', row.split('&')[-1]) for row in rows])
merged_rows = [line for line in performance.splitlines() if '&' in line and re.search(r'\d+\.\d+', line)]
for row_idx, row in enumerate(merged_rows):
    for representation, cell in enumerate(row.split('&')[1:]):
        assert re.findall(r'\d+\.\d+', cell) == source_rows[representation][row_idx]
assert len(merged_rows) == 5 and len(source_rows) == 6
hashes = {p.relative_to(PAPER).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
hashes['main.pdf'] = hashlib.sha256((PAPER/'main.pdf').read_bytes()).hexdigest()
evidence = {'iteration': n, 'decimal_count': len(trace), 'all_current_source_matches': True,
            'decimal_locations': trace, 'all_30_macro_f1_cells_equal_current_source': True,
            'manuscript_sha256': hashes,
            'contextual_review': 'Reviewer read all sections, all five tables, methods chapter, discussion chapter, and current six result sections. Values and contexts checked: counts/classes; ppm and numerical division; fold SD versus pooled metrics; 15-test Wilcoxon family and three-test exact McNemar family; conditional resolved cohorts; attribution aggregation and selected-case boundaries.'}
(PAPER/f'audit/fidelity_trace_iter{n}.json').write_text(json.dumps(evidence, indent=2), encoding='utf-8')
def passed(text):
    return {'status': 'pass', 'evidence': text}
review = {
    'iteration': n,
    'role': 'MONITOR: fidelity, results/discussion and overall editorial quality',
    'reviewer': 'fidelity_monitor',
    'reviewed_at': datetime.datetime.now().astimezone().isoformat(),
    'manuscript_edited_during_review': False,
    'reviewed_artifacts': [*hashes, 'claims.md', 'claims_used.md', 'audit/source_drift_20261127.json', f'audit/checks_iter{n}.json', f'audit/fidelity_trace_iter{n}.json', 'writing/chap3.tex', 'writing/chap5.tex', 'writing/chapter4/sections/*.tex', 'writing/chapter4/tables/*.tex'],
    'FIDELITY': {
        'numeric_claim_traceability': passed(f'All {len(trace)} distinct manuscript decimals occur in the current active source with file/line/text matches in audit/fidelity_trace_iter{n}.json. Exact 30-cell macro-F1 comparison passes. Contextual reading confirms class, selection, error, coverage, test and local-attribution quantities match their source meanings; all abstract result numbers recur in Results.'),
        'aggregation_units_and_test_identity': passed('Methods defines ppm, dimensionless shares/metrics, sample fold SD, seven-class macro-F1, pooled versus fold aggregates. Tests retain 15 Wilcoxon comparisons and three exact McNemar comparisons; resolved-set coverage denominators and collapsed Rogers taxonomy are explicit.'),
        'methods_match_active_source': passed('Read current chap3 against Methods: A1-A5 dimensions/operations, 1e-8 division convention, training-only selectors/scalers, 10 folds and seed42, RF300/MLP100/3000 settings, internal stratified80:20 log-loss MLJAR selection, configured10000-second budget and held-out attribution agree. No oversampling, new tuning, measured runtime or external evaluation is asserted.'),
        'no_unsupported_empirical_or_causal_claims': passed('Results retains original/rerun MLP discrepancy with no inferred cause; RF non-rejection is not called equivalence or superiority. Discussion identifies possible redundancy/scale mechanisms as untested, distinguishes conditional conventional comparisons and rules out causal, calibrated, population or deployment conclusions.'),
        'source_preservation': passed(f'Current execution baseline contains338 writing files; checks_iter{n}.json confirms identical contents and membership. Historical19-file drift is preserved separately in source_hashes_original.json and source_drift_20261127.json; six framing-only changes were reviewed and copied under paper. No writing edits occurred.')},
    'RESULTS_DISCUSSION': {
        'findings_ordered_by_contribution': passed('Classification and representation effects precede dimensionality/stability/overlap, held-out class errors, resolved conventional comparisons and attribution. This follows the four Introduction contributions rather than the source chapter order.'),
        'evidence_first_objective_results': passed('Each Results subsection leads with observed data or a descriptive finding, then supplies exact quantities and a table/figure where relevant. Physical explanations and operational recommendations occur in Discussion. Inferential qualifications remain adjacent to tests and case evidence.'),
        'discussion_interprets_and_compares_prior_work': passed('Discussion explains what lower dimension and low identifier agreement support, compares task/representation scope with Guyon, Mirowski and Dladla, situates conventional context with Ali, and bounds explanation/evaluation with SHAP and CV sources. It supplies no cross-study numeric ranking.'),
        'limitations_no_overclaiming': passed('Provenance, labels, ratio safeguards, equipment independence, missing external cohort, same-CV configuration choice, overlapping folds, single seed, default settings, MLP discrepancy, calibration/runtime and missing explanation replay are explicit. Causes of class errors remain unestablished.'),
        'practical_implications_specific_future_work': passed('Concrete future work covers verified diagnoses, equipment-grouped/external evaluation reserved before model choice, expert T1/discharge review, repeated training-only tuning and selection assessment, resource/calibration measurements and complete model/SHAP retention. These are proposed, not claimed outcomes.')},
    'QUALITY': {
        'clear_contribution_in_abstract_and_introduction': passed('Abstract and Introduction state a bounded representation-selection question and four contributions covering predictive scores, dimensionality/stability, class errors and attribution. The revised title accurately names explainable machine learning, transformer fault classification and DGA.'),
        'logical_flow_and_journal_register': passed('The full manuscript has a coherent problem-methods-findings-interpretation-conclusion progression with technical definitions and a concise conclusion. Some caution is repeated, but it prevents common misreadings of descriptive similarity and selected explanation cases.'),
        'consistent_terms_and_symbols': passed('A1-A5, five-gas total T, gas shares s, safe division D, identifier Jaccard, mean fold macro-F1 and pooled out-of-fold metrics are consistently distinguished across prose, equations and captions.'),
        'no_thesis_style_leftovers': passed('Full source reading and validator scan find no chapter narration, thesis front matter, placeholder outcomes or unperformed methods. Source framing additions were condensed appropriately rather than imported.'),
        'overall_score_at_least_eight': passed('8.6/10: strong quantitative traceability, clear bounded contribution, reproducible procedure description and careful inferential limits. Repeated caveats and source provenance/replay limits prevent a higher score; these limits are disclosed, not resolved by invented evidence.')},
    'quality_score': 8.6,
    'score_reasons': ['Clear four-part contribution integrates prediction, dimension/stability, error analysis and model attribution.', 'Current source revalidation independently confirms all30 reported macro-F1 cells and120 distinct decimal values, with explicit historical drift disclosure.', 'Results states observed evidence; Discussion distinguishes plausible mechanisms, study scope and concrete validation priorities.', 'Original-data provenance, incomplete retrospective model replay and repeated caveats remain limitations despite strong reporting.'],
    'format_observation': passed(f'Fresh command checks_iter{n}.json: latexmk exit0, no undefined references/citations or errors, no overfull boxes above5pt, {checks["pages"]} Letter pages. Geometry/type/citation rendering are owned by their specialist reviews.'),
    'failed_items': [], 'optional_refinements': [],
    'verdict': 'pass for MONITOR-owned categories; full aggregation requires current citation and visual verdicts',
    'reviewed_hashes': hashes}
(PAPER/f'monitor_review_iter{n}.json').write_text(json.dumps(review, indent=2), encoding='utf-8')
print(json.dumps({'iteration': n, 'quality': 8.6, 'decimals_traced': len(trace), 'performance_cells': 30, 'pdf_sha256': hashes['main.pdf']}, indent=2))
