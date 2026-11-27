"""Evidence-supported editorial repair of Chapter2; no experimental computation."""
from pathlib import Path
import re,json
R=Path(__file__).resolve().parents[2]
p=R/'writing/chap2.tex';s=p.read_text(encoding='utf-8')
def between(start,end,new):
 global s
 a=s.index(start);b=s.index(end,a);s=s[:a]+new+'\n\n'+s[b:]
def exact(old,new):
 global s
 assert old in s,old[:100];s=s.replace(old,new)
def lt(caption,label,heads,rows,fractions):
 n=len(heads);spec='@{}'+'\n'.join(r'>{\raggedright\arraybackslash}p{(\linewidth - '+str(2*(n-1))+r'\tabcolsep) * \real{'+str(f)+'}}' for f in fractions)+'@{}'
 return r'\begingroup\small\begin{longtable}{'+spec+'}\n'+r'\caption{'+caption+r'}\label{'+label+r'}\\'+'\n'+r'\toprule'+'\n'+' & '.join(heads)+r'\\'+'\n'+r'\midrule\endhead'+'\n'+r'\bottomrule\endlastfoot'+'\n'+'\n'.join(' & '.join(row)+r'\\' for row in rows)+'\n'+r'\end{longtable}\endgroup'
# A roadmap using persistent labels rather than typed numbers.
between('This chapter reviews existing literature',r'\section{Dissolved Gas Analysis',r'''This chapter reviews dissolved gas analysis (DGA), machine learning and model interpretation for transformer fault classification. Sections~\ref{dissolved-gas-analysis-dga-for-transformers} and~\ref{conventional-dga-interpretation-methods} introduce the gas measurements and conventional interpretation methods. Sections~\ref{machine-learning-in-dga-fault-classification}--\ref{machine-learning-classification-algorithms} review learned classification, feature representations and classifier families. Sections~\ref{data-challenges-and-evaluation-metrics} and~\ref{explainable-ai-xai-for-dga-fault-models} examine evaluation and explanation, followed by the study's research focus in Section~\ref{research-gap-and-chapter-summary}.

The literature includes gases, models and evaluation tasks beyond those available in this project's experiments. Such background is distinguished from the five-gas, five-classifier procedure implemented in Chapter~\ref{chap:methodology}. Published metrics are reported only with an identifiable source and its evaluation context; values from different datasets or label schemes do not form a common benchmark.''')
between('DGA is a standard tool',r'\section{Conventional DGA',r'''DGA supports transformer condition monitoring by measuring gases dissolved in insulating oil. Commonly analysed gases include hydrogen (H$_2$), methane (CH$_4$), ethane (C$_2$H$_6$), ethylene (C$_2$H$_4$), acetylene (C$_2$H$_2$), carbon monoxide (CO) and carbon dioxide (CO$_2$). Fault-related heating and electrical activity can produce changes in gas-generation patterns, while oil and cellulose degradation contribute different diagnostic information \parencite{Mirowski2012DGA,Ali2023ConventionalDGA}.

IEEE C57.104-2019 and IEC 60599:2022 provide interpretation guidance rather than a guarantee that every gas sample yields an unambiguous fault diagnosis \parencite{IEEEC57104,IEC60599}. Interpretation also depends on operating history, gas trends and measurement context. The five-gas experimental dataset used in this thesis does not contain CO or CO$_2$; their discussion here describes the wider diagnostic literature.''')
conventional=lt('Conventional DGA methods: inputs and interpretation limits.','tab:ch2:conventional',['Method','Inputs','Interpretation','Limitations'],[
['Key Gas','Characteristic gas patterns, with supporting gases','Associates a pattern with a possible fault process','Requires context; the largest raw concentration alone is insufficient'],
['Dornenburg ratios',r'CH$_4$/H$_2$, C$_2$H$_2$/C$_2$H$_4$, C$_2$H$_2$/CH$_4$, C$_2$H$_6$/C$_2$H$_2$','Thermal and discharge patterns','Applicability and ratio limits must be satisfied'],
['Rogers ratios',r'CH$_4$/H$_2$, C$_2$H$_2$/C$_2$H$_4$, C$_2$H$_4$/C$_2$H$_6$','Ratio-coded fault patterns','Some combinations are unresolved; variant must be specified'],
['IEC ratios',r'CH$_4$/H$_2$, C$_2$H$_2$/C$_2$H$_4$, C$_2$H$_4$/C$_2$H$_6$','Electrical and thermal categories','Interpret with the standard guidance and case context'],
['Duval Triangle 1',r'CH$_4$, C$_2$H$_4$, C$_2$H$_2$ percentages','Six basic fault categories and mixed DT zone','No Normal zone; requires an appropriate diagnostic context'],
['Duval pentagons',r'H$_2$, CH$_4$, C$_2$H$_6$, C$_2$H$_4$, C$_2$H$_2$','Five-gas graphical interpretation','Pentagon versions have different regions and purposes']],[.19,.31,.24,.26])
between('Traditional DGA methods use',r'\section{Machine Learning in DGA',r'''Conventional methods interpret characteristic gas patterns, concentration levels or gas ratios. The Key Gas approach considers characteristic and supporting gases; it should not be reduced to selecting whichever raw concentration is largest. Dornenburg, Rogers and IEC methods apply specified ratio combinations and interpretation rules, while Duval methods use relative gas proportions in graphical regions \parencite{Ali2023ConventionalDGA,Suwarno2024MultiMethod}.

Table~\ref{tab:ch2:conventional} summarises these approaches without treating any published error rate as universal. For Triangle 1, the mixed DT region is distinct from the six basic fault categories. The pentagon versions extend the gas representation but should not be assumed to share identical diagnostic regions. Ratio safeguards, gas-level applicability and unresolved outputs matter when comparing conventional diagnoses with model predictions. The supplementary comparisons in Chapter~\ref{chap:results} concern the implemented procedures and their resolved case sets.

'''+conventional+r'''

\emph{Sources:} \textcite{Ali2023ConventionalDGA} and the method descriptions in \textcite{Suwarno2024MultiMethod}; standards guidance is identified in \textcite{IEEEC57104,IEC60599}.''')
between('Machine learning has been widely applied',r'\section{DGA Feature',r'''Machine learning provides a way to estimate relationships between gas measurements and reference labels from data. \textcite{Mirowski2012DGA} reviewed statistical methods for failure prediction and showed that preprocessing and model choice affect predictive behaviour. Their binary failure-prediction and time-to-failure tasks differ from the seven-class fault classification evaluated here.

\textcite{Ekojono2022DGA} compared six learners for implementations of Duval Triangle 1, 4 and 5. Their study used ten-fold cross-validation and reported Random Forest as the best performer for most of the evaluated methods. This is evidence about those tasks, rather than proof that Random Forest is always the best DGA classifier. The systematic review by \textcite{Dladla2025SLR} likewise documents a range of algorithms and evaluation settings.

Limited records, class imbalance and differences in reference labels complicate evaluation. Complex fitted models can also be difficult to interpret \parencite{Lundberg2017SHAP}. These considerations motivate a comparison of representations and classifiers under a common protocol, together with the interpretation methods discussed in Section~\ref{explainable-ai-xai-for-dga-fault-models}.''')
exact('a complete DGA sample includes seven key gas features','commonly analysed DGA variables include the seven gases')
exact('(Other gases such as oxygen or nitrogen\nmay be measured but usually remain constant and are excluded from\ndiagnostics.)','Other gases, such as oxygen and nitrogen, may also be measured; their usefulness depends on the diagnostic task and measurement context.')
s=s.replace('Mirowski and LeCun (2012) therefore applied a log transform to stabilize\nthis variability.',r'\textcite{Mirowski2012DGA} used logarithmic preprocessing to address this variability.')
s=s.replace('For\nexample, Rogers ratios effectively classify fault type across\ntransformers of different sizes.','Ratios reduce dependence on a common concentration scale, but do not eliminate differences in gas generation or operating context.')
s=s.replace('Mirowski and LeCun (2012)\nshowed',r'\textcite{Mirowski2012DGA} showed')
s=s.replace('features, careful selection is critical (see Section 2.4.4).',r'features, selection and dimensionality reduction require consideration (Section~\ref{feature-selection-methods}).')
between('Our first objective will examine',r'\subsection{Feature Selection',r'''This study compares the implemented A1--A5 representations: raw gases, existing ratios, a five-gas total and shares, algebraic expansion and two training-fold selection procedures. It does not claim to identify a globally optimal representation or include a separate ratios-only experiment.''')
exact(r'\textbf{Principal Component Analysis (PCA)} can combine gas features',r'\textbf{Principal component analysis (PCA)} is feature extraction rather than selection of original variables: it can combine gas features')
between('In this work, we will explore',r'\section{Machine Learning Classification',r'''These methods illustrate the broader feature-engineering literature \parencite{Guyon2003FS}. The implemented comparison uses FeatureWiz and MLJAR within the outer training partitions. SHAP is used for interpretation; it is not a separately benchmarked selection track in this experiment.''')
between('Bacha \\emph{et al.} (2012)',r'\textbf{Strengths:}',r'''\textcite{Bacha2012SVM} investigated SVM-based fault diagnosis from DGA. In a survey of 124 papers published during 2014--2024, \textcite{Dladla2025SLR} reported SVM usage of 32\%, excluding hybrid algorithms. That percentage describes the survey's method distribution, not a performance score or a universal prevalence estimate.\\''')
s=s.replace('It is less prone to overfitting when parameters are\ntuned, and it provides a unique optimal solution. SVM also handles\nnon-numeric labels well through one-vs-rest schemes.','Its behaviour depends on the kernel, regularisation and data representation. Multiclass implementations combine suitable class-comparison strategies; tuning does not guarantee freedom from overfitting.')
s=s.replace('threshold questions (e.g.~``CH$_4$\n\\textgreater{} 10 ppm?\'\')','threshold questions (for example, whether a gas concentration exceeds a learned cutoff)')
s=s.replace('human-readable rule (e.g.~``IF\nCH$_4$/H$_2$ \\textgreater{} 0.2 AND C$_2$H$_2$ \\textgreater{} 5 ppm THEN\nfault=T2\'\').','human-readable rule. Any numerical cutoffs must come from a fitted model or a verified diagnostic rule, rather than an illustrative example.')
s=s.replace('they can\nhandle missing values (by surrogate splits).','missing-value handling depends on the particular tree implementation.')
s=s.replace('gas/ration','gas/ratio').replace('heterogenous','heterogeneous').replace('SHapley values','Shapley values')
between('RF is one of the most successful',r'\textbf{Strengths:}',r'''RF is widely considered in DGA comparisons. \textcite{Ekojono2022DGA} found it performed best for most of their tested Duval-method implementations. RF can also provide importance scores, although the interpretation of those scores depends on the fitted model and feature dependencies.\\''')
s=s.replace('RF significantly reduces overfitting compared to a\nsingle tree. It is robust to noise and outliers, and naturally handles\nmissing values.','Averaging across trees can reduce the variability of an individual tree. Robustness and missing-value handling depend on the data and implementation.')
s=s.replace('It generally yields high\naccuracy out-of-the-box without extensive tuning.','Its predictive performance still requires evaluation under the intended protocol.')
between('Because of its strong performance and ease of use, RF',r'\subsection{k-Nearest',r'''RF is one of the five downstream classifiers in this study and is used for the detailed saved SHAP analysis. This does not constitute an additional RF-importance selection experiment.''')
s=s.replace('k-Nearest Neighbors\n(k-NN)','k-Nearest Neighbours (kNN)')
s=s.replace('Because it is nonparametric, k-NN can model arbitrary decision\nboundaries by simply storing all examples.','It estimates labels from local training examples, so its usefulness depends on the distance metric, neighbourhood size and representation.')
s=s.replace('k-NN makes no assumptions about the underlying\ndistribution.','k-NN does not fit a specified parametric class-distribution model, but it relies on meaningful neighbourhoods in the chosen feature space.')
between('Empirical studies often find',r'\subsection{Logistic Regression',r'''The unsupported numerical comparison previously attributed to a study that did not evaluate kNN is not retained. In this experiment, kNN provides a distance-based comparison whose scaling and feature dependence can be examined under the same evaluation protocol.''')
# Replace the audit-style sentence with ordinary academic prose.
s=s.replace('The unsupported numerical comparison previously attributed to a study that did not evaluate kNN is not retained. ','Relative ranking against other classifiers is dataset-dependent. ')
s=s.replace('Boosting achieves very high accuracy by combining\nmany weak trees. It often wins ML competitions and can handle missing\nvalues and mixed types.','Boosting combines successive weak learners to optimise a specified loss. Predictive accuracy and support for missing values or categorical inputs depend on the implementation and task.')
between('GBM methods strike a good balance',r'\subsection{XGBoost}',r'''Boosting methods are reviewed as background. Xgboost and LightGBM are available within the MLJAR selection procedure; they are not additional downstream classifiers in the five-model comparison.''')
between('XGBoost has been successfully applied',r'\textbf{Strengths:}',r'''\textcite{Udeh2026Moderate} compared nine models on 1,097 expert-labelled records using three severity classes. They reported XGBoost mean macro-F1 of $0.757\pm0.073$. Their severity task differs from this thesis's seven fault classes, so these values are not a direct benchmark for Chapter~\ref{chap:results}.\\''')
s=s.replace('As a high-capacity learner, XGBoost often yields the\nbest classification metrics in transformer fault studies.','XGBoost provides an efficient implementation of regularised tree boosting \parencite{Chen2016XGBoost}.')
s=s.replace('XGBoost models are large and opaque without\nexplainability tools.','The size and interpretability of XGBoost models depend on the number and depth of trees and the explanation method.')
between('Moreover,\nXGBoost\'s strength',r'\section{Data Challenges',r'''In the study by \textcite{Udeh2026Moderate}, difficulty distinguishing the Moderate class remained despite the aggregate score. Such a result motivates per-class diagnostics rather than a claim that one model is universally best. This thesis interprets the selected FeatureWiz--Random Forest procedure after evaluating the implemented five-classifier comparison.

\subsection{Multilayer Perceptron (MLP)}\label{multilayer-perceptron-mlp}

An MLP combines learned affine transformations and nonlinear activations to model relationships between inputs and class outputs. It offers a nonlinear comparison to distance-based, kernel and tree methods \parencite{Bishop2006PRML}. Training, scaling and regularisation affect its behaviour; a neural-network architecture alone does not guarantee better performance on small or imbalanced datasets. The implemented MLP configuration is specified in Chapter~\ref{chap:methodology}.''')
between('Transformer DGA datasets pose',r'\textbf{Evaluation metrics:}',r'''DGA datasets may contain limited or imbalanced records, missing measurements and reference labels derived under different protocols. Such properties affect both training and interpretation of reported metrics \parencite{Dladla2025SLR,Laburu2024Insights}. For example, \textcite{Udeh2026Moderate} reported that 83.3\% of Moderate validation cases were predicted Normal by XGBoost in their severity-classification study. This illustrates a task-specific class weakness rather than an error rate for the present dataset.

Fault-type terminology must also be distinguished from severity labels. In the seven-class task evaluated here, PD denotes partial discharge, D1 and D2 denote discharge categories, and T1--T3 denote thermal categories. An appropriate treatment of missing data or class imbalance depends on the actual dataset and must be fitted using training data when it learns data-dependent parameters. Stratification preserves class representation in folds; it does not itself rebalance the training distribution.''')
between('Many DGA studies report',r'\textbf{Table 2.2.',r'''\textcite{Ekojono2022DGA} used accuracy, AUC, F1, precision and recall in their ten-fold evaluation. In this thesis, the saved comparison reports accuracy and macro-F1, supplemented by precision, recall, per-class F1 and confusion diagnostics where available. It does not report class-wise AUC as a common outcome across all five classifiers.''')
features=lt('DGA feature representations and their scope.','tab:ch2:features',['Type','Examples','Potential role','Evidence'],[
['Gas concentrations',r'H$_2$, CH$_4$, C$_2$H$_6$, C$_2$H$_4$, C$_2$H$_2$, CO, CO$_2$','Retain absolute gas levels; available gases vary by dataset',r'\parencite{Mirowski2012DGA,Ali2023ConventionalDGA}'],
['Gas ratios',r'CH$_4$/H$_2$, C$_2$H$_2$/C$_2$H$_4$, C$_2$H$_4$/C$_2$H$_6$','Describe relative patterns; denominator safeguards are needed',r'\parencite{Ali2023ConventionalDGA}'],
['Transformed or derived','Logarithms, totals and relative gas shares','Represent skew or combined measurements; definitions must be stated',r'\parencite{Mirowski2012DGA}'],
['Transformer metadata','Age, nominal power and voltage, where available','Provide operating/equipment context; absent from this experimental input',r'\parencite{Mirowski2012DGA}']],[.18,.28,.30,.24])
between(r'\textbf{Table 2.2.',r'\section{Explainable AI',features+r'''

A total or share must identify which gases are included. Chapter~\ref{chap:methodology} therefore defines a five-gas total without calling it standard TDCG.''')
# Remove the old final performance table before adding a traceable table in numerical order.
start=s.index(r'\textbf{Table 2.3.');s=s[:start].rstrip()+'\n'
perf=lt('Selected published comparisons with verified evaluation scope.','tab:ch2:performance',['Study','Task and protocol','Verified finding'],[
[r'\textcite{Ekojono2022DGA}','Six learners for implementations of Duval Triangle 1, 4 and 5; ten-fold evaluation','RF performed best for most tested methods; exact unverified score ranges are not reproduced'],
[r'\textcite{Udeh2026Moderate}','Nine models; 1,097 records; three severity classes',r'XGBoost macro-F1 $0.757\pm0.073$; reported severe-class AUC at least 0.881']],[.23,.38,.39])
pos=s.index(r'\section{Explainable AI');s=s[:pos]+perf+r'''

\emph{Note:} Table~\ref{tab:ch2:performance} summarises different studies, not a ranking on common cases. Their tasks and protocols differ from one another and from this project's seven-class evaluation.

'''+s[pos:]
xai=lt('Examples of model interpretation in DGA research.','tab:ch2:xai',['Study','Interpretation approach','Supported scope'],[
[r'\textcite{Zhang2022BiLevelXAI}','Bi-level learning with feature explainability','An existing explainable fault-diagnosis approach; not evidence that explanation verifies causal mechanisms'],
[r'\textcite{Hu2025InterpretableEdge}','Interpretable machine learning for edge inference','Combines learned diagnosis and feature interpretation within its reported application'],
[r'\textcite{Udeh2026Moderate}','SHAP analysis of severity classification','Examines the Moderate-class bottleneck; severity classes differ from this thesis fault labels']],[.25,.31,.44])
between('Modern ML models achieve high accuracy',r'\section{Research Gap',r'''Complex predictive models can be difficult to interpret. SHAP assigns feature-level contributions to predictions within an additive explanation framework \parencite{Lundberg2017SHAP}. Tree-specific algorithms make attribution practical for tree ensembles \parencite{Lundberg2019TreeSHAP}. The explained output scale depends on the model and configuration: it should not universally be described as class log-odds. Explanations describe fitted model behaviour and do not, by themselves, establish physical causality or independent diagnostic validity.

Table~\ref{tab:ch2:xai} identifies verified examples of explainable DGA modelling. In particular, the Heliyon multi-method paper by \textcite{Suwarno2024MultiMethod} studies conventional-method integration and Random Forest rather than the TreeSHAP analysis previously attributed to it. The explainable approaches of \textcite{Zhang2022BiLevelXAI} and \textcite{Hu2025InterpretableEdge} demonstrate that interpretation is already an established research direction. A numerical agreement between an attribution and domain expectations should be assessed alongside classification errors, feature dependence and the scope of the explained model.

'''+xai+r'''

The present study uses SHAP to inspect held-out predictions from the selected FeatureWiz--Random Forest procedure. Chapter~\ref{chap:results} distinguishes global absolute importance, class-output aggregation and deliberately selected local cases, and discloses missing full-array/additivity replay evidence.''')
start=s.index('The reviewed literature shows');s=s[:start]+r'''The reviewed literature supports three connected design choices. Feature construction determines the information and redundancy presented to a classifier; comparisons require attention to common data and evaluation protocols; and explanations must be assessed as descriptions of model behaviour rather than proof of physical mechanisms. Published results vary with task definitions, including the distinction between fault-type and severity classification.

This study addresses these issues through a controlled comparison of the implemented A1--A5 representations and five classifiers on the same available dataset. FeatureWiz and MLJAR are evaluated within training folds, and the selected classifier is examined using saved out-of-fold diagnostics and SHAP summaries. The contribution is this specified comparison and its transparent evidence boundaries, rather than an unsupported claim that no prior explainable DGA comparison exists. Chapters~\ref{chap:methodology} and~\ref{chap:results} describe the implementation and findings.
'''
# Clean prose and normalise terminology without changing any Chapter4 file.
s=s.replace('\\textbf{Linking:} ','').replace('gas/ration','gas/ratio').replace('k-NN','kNN').replace('KNN','kNN')
s=s.replace('normalization','normalisation').replace('generalization','generalisation').replace('behavior','behaviour').replace('labeled','labelled').replace('modeling','modelling').replace('normalized','normalised').replace('stabilize','stabilise').replace('maximize','maximise').replace('over-specialize','over-specialise')
s=s.replace('Section~2.9',r'Section~\ref{explainable-ai-xai-for-dga-fault-models}').replace('useful for 2.4.4',r'discussed in Section~\ref{feature-selection-methods}')
p.write_text(s,encoding='utf-8')
# Install primary-verified literature metadata; replace the previously incomplete Mirowski/TreeSHAP records.
p=R/'writing/BibThesis.bib';b=p.read_text(encoding='utf-8')
for row in json.loads((R/'writing/submission_qa/literature_bib_metadata.json').read_text(encoding='utf-8-sig')):
 fields={k:v for k,v in row.items() if k not in {'key','type','version'}}
 if row['key']=='Lundberg2019TreeSHAP':
  fields['note']='Preprint; version 3 revised 7 March 2019; originally submitted 2018';fields['eprinttype']=fields.pop('archivePrefix').lower()
 fields={('journaltitle' if k=='journal' else k):v for k,v in fields.items()}
 entry='@'+row['type']+'{'+row['key']+',\n'+',\n'.join('  '+k+' = {'+v+'}' for k,v in fields.items())+'\n}'
 match=re.search(r'@\w+\{'+row['key']+r',.*?\n\}',b,re.S)
 if match:b=b[:match.start()]+entry+b[match.end():]
 else:b+='\n'+entry+'\n'
p.write_text(b,encoding='utf-8')
print('Chapter2 literature, source scope, cross-references, real captions and terminology repaired; authentic bibliography metadata installed.')
