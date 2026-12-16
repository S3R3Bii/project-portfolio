"""Build the visual paper and a compact, inspectable evidence explorer."""
from pathlib import Path
from datetime import datetime
from hashlib import sha256
import csv, html, json, re, sqlite3, textwrap
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image as PILImage
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak, Preformatted
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT

ROOT=Path(__file__).resolve().parent; O=ROOT/'outputs'; WEB=ROOT/'showcase'; WEB.mkdir(exist_ok=True)
FIG=O/'figures'; FIG.mkdir(exist_ok=True)
M=json.loads((O/'metrics.json').read_text()); L=json.loads((O/'policy_lock.json').read_text()); A=json.loads((O/'data_audit.json').read_text()); V=json.loads((O/'independent_audit.json').read_text())
assert V['pass']
LABELS=json.loads((O/'labels.json').read_text()); P=list(csv.DictReader((O/'predictions.csv').open(encoding='utf-8',newline='')))
BLUE='#28748c'; RUST='#b45137'; NAVY='#132e42'; GRAY='#60727b'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':NAVY,'text.color':NAVY,'axes.edgecolor':'#9fadb2','savefig.facecolor':'white'})
def save(fig,name):
    fig.savefig(FIG/f'{name}.png',dpi=145,bbox_inches='tight'); fig.savefig(FIG/f'{name}.svg',bbox_inches='tight')
    PILImage.open(FIG/f'{name}.png').convert('RGB').save(WEB/f'{name}.webp',quality=88,method=6)
    plt.close(fig)
def charts():
    fig,ax=plt.subplots(figsize=(8.1,3.7))
    for name,label,color in [('lexical','TF-IDF + logistic regression',RUST),('semantic','Frozen MiniLM + logistic regression',BLUE)]:
        c=[x for x in M[name]['curve'] if x['accepted']>=100]
        ax.plot([x['coverage']*100 for x in c],[x['error_rate']*100 for x in c],color=color,lw=2.3,label=label)
        f=M[name]['referral']; ax.scatter([100*f['coverage']],[100*f['error_rate']],s=85,color=color,zorder=5,edgecolors='white',linewidths=1)
        ax.annotate(f"Frozen policy: {f['coverage']:.1%} coverage\n{f['errors']}/{f['accepted']} errors",(100*f['coverage'],100*f['error_rate']),xytext=(-112,32 if name=='semantic' else 55),textcoords='offset points',fontsize=8.5,arrowprops={'arrowstyle':'-','color':color},color=color,bbox={'facecolor':'white','edgecolor':'none','alpha':.85,'pad':2})
    ax.axhline(5,color=GRAY,ls='--',lw=1,label='Illustrative 5% error target')
    ax.set(xlim=(0,102),ylim=(0,15),xlabel='Queries accepted for intent suggestion (%)',ylabel='Error among accepted queries (%)',title='More coverage means less human review - and more risk')
    ax.grid(alpha=.15);ax.legend(loc='upper left',frameon=False,fontsize=8);fig.tight_layout();save(fig,'risk_coverage')
    fig,ax=plt.subplots(figsize=(8.1,3.6));ax.set_axis_off()
    boxes=[(.01,.61,.25,.25,'10,003 training rows\n62 removed by text audit'),(.36,.61,.25,.25,'9,941 eligible rows\nstratified, seed 1729'),(.71,.61,.27,.25,'3,080 official test rows\nseparate; scored last')]
    for x,y,w,h,t in boxes:ax.add_patch(plt.Rectangle((x,y),w,h,facecolor='#e9f1f3',edgecolor=BLUE,lw=1.3));ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=10)
    ax.annotate('',(.35,.735),(.27,.735),arrowprops={'arrowstyle':'->','color':BLUE})
    for x,n,label in [(.01,6958,'Fit vocabulary / models'),(.34,1491,'Calibrate probabilities'),(.67,1492,'Choose policy / model')]:
        ax.add_patch(plt.Rectangle((x,.10),.30,.28,facecolor='white',edgecolor=BLUE,lw=1.3));ax.text(x+.15,.24,f'{n:,}\n{label}',ha='center',va='center',fontsize=10)
    for x in [.16,.49,.82]:ax.annotate('',(x,.39),(.49,.60),arrowprops={'arrowstyle':'->','color':GRAY,'lw':.9})
    ax.text(.5,.015,'No exact-normalized text fingerprint crosses these partitions.',ha='center',fontsize=9,color=GRAY)
    fig.tight_layout();save(fig,'data_flow')
    fig,ax=plt.subplots(figsize=(8.1,3.35))
    names=['Training-majority reference','TF-IDF + logistic regression','Frozen MiniLM + logistic regression']; vals=[M[k]['accuracy']*100 for k in ['majority','lexical','semantic']]
    ax.barh(np.arange(3),vals,color=['#bdc8cc',RUST,BLUE],height=.5)
    for i,k in enumerate(['lexical','semantic'],1):
        low,high=M[k]['accuracy_ci95'];val=vals[i];ax.errorbar(val,i,xerr=[[val-low*100],[high*100-val]],color=NAVY,capsize=3,lw=1)
    for i,v in enumerate(vals):ax.text(v+1.1,i,f'{v:.1f}%',va='center',fontsize=11)
    ax.set(yticks=np.arange(3),yticklabels=names,xlim=(0,104),xlabel='Correct top-1 intent (%)',title='Same final test: 3,080 queries across 77 intents');ax.invert_yaxis();ax.grid(axis='x',alpha=.15);fig.tight_layout();save(fig,'model_comparison')
    fig,ax=plt.subplots(figsize=(8.1,3.7))
    for name,label,color in [('lexical','TF-IDF',RUST),('semantic','MiniLM',BLUE)]:
        bins=M[name]['reliability_bins'];ax.plot([x['confidence'] for x in bins],[x['accuracy'] for x in bins],'-o',color=color,label=label,ms=4)
    ax.plot([0,1],[0,1],'--',color=GRAY,lw=1,label='Perfect-bin calibration reference')
    ax.set(xlim=(0,1),ylim=(0,1),xlabel='Mean calibrated top-1 confidence',ylabel='Observed top-1 accuracy',title='Reliability on the final test (10 equal-width bins)');ax.grid(alpha=.15);ax.legend(frameon=False,fontsize=8);fig.tight_layout();save(fig,'reliability')
    pairs=list(csv.DictReader((O/'confusion_pairs.csv').open()))[:6]
    fig,ax=plt.subplots(figsize=(8.1,3.8));ys=np.arange(len(pairs))
    labels=['\n'.join(textwrap.wrap(r['truth'].replace('_',' ')+' -> '+r['prediction'].replace('_',' '),47)) for r in pairs]
    ax.barh(ys,[int(r['count']) for r in pairs],color=RUST,height=.58);ax.set(yticks=ys,yticklabels=labels,xlim=(0,7),xlabel='Misclassified queries',title='The remaining errors often cross nearby intent boundaries')
    ax.invert_yaxis();ax.tick_params(axis='y',labelsize=8);ax.grid(axis='x',alpha=.15);fig.tight_layout();save(fig,'confusion_pairs')

def paper():
    """Typeset the saved results and export the same text, tables and links as Markdown."""
    from reportlab import rl_config
    from reportlab.pdfgen.canvas import Canvas

    ink = colors.HexColor(NAVY)
    teal = colors.HexColor("#115B71")
    muted = colors.HexColor("#405B68")
    tint = colors.HexColor("#EAF3F5")
    hairline = colors.HexColor("#C8D8DD")
    left, width = 50, 512
    pages, narrative = [], []

    def style(name, size, leading, face="Helvetica", color=ink, alignment=0):
        return ParagraphStyle(name=name, fontName=face, fontSize=size, leading=leading,
                              textColor=color, alignment=alignment)
    body = style("Body", 10.9, 14.7)
    large = style("Lead", 12, 16.2)
    note = style("Note", 9.5, 12.6, color=muted)
    heading = style("Heading", 13.4, 16.2, "Helvetica-Bold", teal)
    title = style("Title", 23, 27.2, "Helvetica-Bold")
    code_style = style("Code", 9.5, 12.3, "Courier")
    repo = "https://github.com/S3R3Bii/project-portfolio/tree/main/projects/banking-intent-atlas"

    def link(url, label):
        return f'<link href="{url}" color="#115B71"><u>{label}</u></link>'

    def markdown(text):
        text = re.sub(r'<link href="([^"]+)"[^>]*><u>(.*?)</u></link>', r'[\2](\1)', text)
        return html.unescape(text.replace("<b>", "**").replace("</b>", "**"))

    def add(item, gap):
        pages[-1][1].append((item, gap))

    def paragraph(text, fmt=body, gap=8):
        narrative.append(markdown(text))
        add(Paragraph(text, fmt), gap)

    def start(section, label):
        pages.append((section, []))
        narrative.append(("# Banking Intent Atlas | " if len(pages) == 1 else "## ") + label)
        add(Paragraph(label, title), 0)

    def subhead(text):
        narrative.append("### " + text)
        add(Paragraph(text, heading), 12)

    def commands(lines):
        narrative.append("```sh\n" + lines + "\n```")
        add(Preformatted(lines, code_style), 7)

    def figure(name, caption, size=480):
        path = FIG / f"{name}.png"
        if not path.exists():
            path = WEB / f"{name}.webp"
        with PILImage.open(path) as source:
            w, h = source.size
        picture = Image(str(path), width=size, height=size*h/w)
        add(picture, 8)
        narrative.append(f"![{caption}](../showcase/{name}.webp)")
        add(Paragraph(caption, note), 5)

    def table(rows, widths, numeric=False):
        # Every table has a text equivalent in the companion export.
        assert sum(widths) == width
        for i, row in enumerate(rows):
            narrative.append(("\n" if i == 0 else "") + "| " + " | ".join(row) + " |")
            if i == 0:
                narrative.append("|" + "---|"*len(row))
        narrative.append("")
        cells = []
        for i, row in enumerate(rows):
            cells.append([
                Paragraph(html.escape(value), style(
                    "Cell", 9.55, 12.2, "Helvetica-Bold" if not i or not j else "Helvetica",
                    colors.white if not i else ink, 2 if numeric and j else 0))
                for j, value in enumerate(row)])
        item = Table(cells, colWidths=widths)
        item.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), ink),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [tint, colors.white]),
            ("LINEBELOW", (0, -1), (-1, -1), .6, hairline),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        add(item, 10)

    names = ("lexical", "semantic")
    lexical, semantic = (M[k] for k in names)
    tf, mini = (M[k]["referral"] for k in names)
    locked = L["models"]
    diff = M["paired_accuracy_difference"]
    low, high = diff["bootstrap_ci95"]
    training = json.loads((O / "training.json").read_text(encoding="utf-8"))
    probes = json.loads((O / "ood_probes.json").read_text(encoding="utf-8"))
    accepted_probes = [p for p in probes if p["model"] == "semantic" and p["accepted"]]
    labels = ("TF-IDF", "MiniLM")

    start("Routing decision", "When should support review a request?")
    paragraph("James N. Jean IV   /   Independent study   /   November 13, 2026   /   Substantial ChatGPT Codex assistance", note)
    paragraph(f"Test MiniLM as a second opinion for support agents. On {semantic['n']:,} banking requests, it sent "
              f"<b>{tf['reviewed']-mini['reviewed']:,} fewer requests</b> to manual review than a word-based classifier. "
              f"It also let <b>{mini['errors']-tf['errors']} more wrong labels</b> through. A wrong queue can mean another transfer for the customer.", large)
    paragraph("Each model picks the most likely reason for contact. If its confidence meets its own cutoff, it suggests that label. Otherwise, it asks a person to classify the request. Both cutoffs were fixed before testing.")
    table([["Official BANKING77 test [1]", "TF-IDF", "MiniLM"],
           ["Confidence cutoff"] + [f"{r['threshold']:.2f}" for r in (tf, mini)],
           ["Requests given a label"] + [f"{r['accepted']:,} ({r['coverage']:.1%})" for r in (tf, mini)],
           ["Sent to a person"] + [f"{r['reviewed']:,} ({1-r['coverage']:.1%})" for r in (tf, mini)],
           ["Wrong among labeled"] + [f"{r['errors']} ({r['error_rate']:.2%})" for r in (tf, mini)],
           ["95% Wilson interval for that error rate"] +
           [f"{r['error_ci95'][0]:.2%} to {r['error_ci95'][1]:.2%}" for r in (tf, mini)]],
          [230, 141, 141], True)
    paragraph("MiniLM made 96 mistakes among 2,755 suggestions. The 325 referrals are outside that denominator. The study never observed how a human would resolve them.", note)
    figure("risk_coverage", "Figure 1. Each dot marks a cutoff chosen on separate data. The curves show other possible trade-offs on this test. The dashed line marks the study's illustrative error target.", 450)
    paragraph("<b>Keep agents in control.</b> MiniLM even accepted a question about photosynthesis. Test a separate screen for requests outside banking before relying on any suggested route.")

    start("Sample and safeguards", "Which requests entered the test?")
    paragraph("BANKING77 contains English online-banking questions with 77 possible reasons for contact. A row is one labeled request. The data cannot tell us whether two requests came from the same person or how far apart they occurred. [1]", large)
    figure("data_flow", "Figure 2. The three lower groups come from the eligible training rows. All official test requests stayed separate. Only their text fingerprints were used to check overlap before scoring.")
    subhead("Remove matching training text before fitting")
    paragraph(f"The text audit excluded {A['training_rows_removed_total']} of {A['raw_train']:,} training rows. "
              f"Of these, {A['training_rows_overlapping_test']} matched official test text. The filter also dropped groups with conflicting training labels and kept the first copy of other duplicates.")
    paragraph("For each fingerprint, the code standardized Unicode text with NFKC, folded letter case and kept only letters and digits. This catches differences such as punctuation. A paraphrase can still look like a new request.")
    subhead("Keep each decision on a separate set of examples")
    paragraph("The split preserved the mix of labels using seed 1729. Of 9,941 eligible requests, 6,958 trained the classifiers, 1,491 calibrated confidence and 1,492 determined when to refer. No fingerprint crossed partitions or appeared in both training and test.")
    subhead("Check whether repeated test questions matter")
    sensitivity = V["models"]["semantic"]["posthoc_unique_unambiguous_test_sensitivity"]
    paragraph(f"The official test included {A['test_duplicate_rows']} repeated rows and one fingerprint with conflicting labels. A later check removed conflicting groups and kept one copy of other texts. MiniLM got {sensitivity['correct']:,} of {sensitivity['n']:,} correct ({sensitivity['accuracy']:.2%}), close to {semantic['accuracy']:.2%} on the full test. This check did not change the policy.")

    start("Full test", "MiniLM chose the right label more often")
    paragraph(f"With a label required for every request, MiniLM got {semantic['correct']:,} right and TF-IDF got {lexical['correct']:,} right. "
              f"The gap was <b>{100*diff['semantic_minus_lexical']:.2f} percentage points</b>. This comparison includes the requests that either model would later refer.", large)
    figure("model_comparison", "Figure 3. First-choice accuracy on all 3,080 requests. The reference always predicts the most common training label. Short lines at the ends of the two classifier bars mark 95% Wilson intervals.", 470)
    table([["Classifier", "Correct", "Accuracy", "Macro F1", "Top three", "Log loss"]] +
          [[name, f"{model['correct']:,}", f"{model['accuracy']:.2%}", f"{model['macro_f1']:.4f}",
            f"{model['top3']:.2%}", f"{model['nll']:.4f}"] for name, model in zip(labels, (lexical, semantic))],
          [97, 77, 85, 85, 84, 84], True)
    paragraph("Macro F1 averages each label's balance of precision and recall, giving every label equal weight. Top three counts requests whose correct label appeared in the first three guesses. Log loss penalizes confident errors. Lower is better.", note)
    paragraph(f"Resampling the same request rows for both models {diff['replicates']:,} times gave a paired 95% interval of "
              f"<b>{low*100:.2f} to {high*100:.2f} points</b> for MiniLM's advantage. It describes these fitted models and omits changes from retraining, customer clustering or future shifts in demand.")
    subhead("What changed between classifiers?")
    paragraph("<b>TF-IDF</b> weights words and pairs of words by their frequency within and across requests. The vocabulary came from the fitting set alone. The model kept negations, used logarithmic term counts and required a term to appear in at least two requests, with a 30,000-feature cap.")
    paragraph("<b>MiniLM</b> encodes the whole sentence into 384 numbers. The pretrained encoder stayed fixed. The ONNX implementation averages token vectors excluding padding and limits text to 256 wordpieces. Both pipelines normalize their vectors to unit length. [2]")

    start("Review policy", "How did 0.66 become the cutoff?")
    paragraph("The rule favored the cutoff that labeled the most requests on a separate set of 1,492 examples while allowing for uncertainty about errors. No official test outcome entered the choice.", large)
    paragraph("First, each model used 1,491 different examples to fit one number called a temperature. Dividing its scores by that number changes confidence while preserving the order of the labels. The fit minimized log loss. [3]")
    paragraph("The next step tested cutoffs from 0.00 to 0.99 in steps of 0.01. To qualify, at least 200 requests had to receive a label and the upper end of the two-sided 95% Wilson interval for errors among those labels had to stay at or below 5%.")
    table([["Before test scoring", "TF-IDF", "MiniLM"],
           ["Fitted temperature"] + [f"{locked[k]['temperature']:.4f}" for k in names],
           ["Selected cutoff"] + [f"{locked[k]['threshold']:.2f}" for k in names],
           ["Policy requests labeled"] + [f"{locked[k]['policy']['accepted']:,} ({locked[k]['policy']['coverage']:.1%})" for k in names],
           ["Wrong labels on policy set"] + [str(locked[k]["policy"]["errors"]) for k in names],
           ["Upper limit of error interval"] + [f"{locked[k]['policy']['error_ci95'][1]:.2%}" for k in names]],
          [230, 141, 141], True)
    paragraph("Within a model, the rule picked the greatest qualifying coverage, breaking ties with the higher cutoff. Between models it favored greater coverage, then macro F1. MiniLM won on coverage. The 5% target was illustrative. Selecting from many cutoffs cannot guarantee that rate on new requests.")
    figure("reliability", f"Figure 4. Each point compares mean confidence and observed accuracy within one of ten equal-width test bins. Few examples can make a bin unstable. The count-weighted mean absolute gap was {lexical['ece10']:.4f} for TF-IDF and {semantic['ece10']:.4f} for MiniLM. These averages can hide individual mistakes.", 445)

    start("Failures", "A confident label for photosynthesis")
    paragraph("The classifier must choose from banking labels. Its highest probability can be large even when none of those labels fits. MiniLM accepted these two questions from a set of 12 hand-written challenges.", large)
    table([["Non-banking question", "Suggested label", "Confidence"]] +
          [[p["text"], p["prediction"].replace("_", " "), f"{p['confidence']:.1%}"] for p in accepted_probes],
          [242, 181, 89])
    paragraph("Both scores exceeded MiniLM's 0.66 cutoff. TF-IDF referred all 12 questions. The prompts were chosen before evaluation to look for failures. They cannot tell a supervisor how often non-banking requests arrive or how often either system will accept them.")
    subhead("An in-scope question can still reach the wrong queue")
    figure("confusion_pairs", "Figure 5. Each row runs from the benchmark label to MiniLM's first choice. Counts cover all 3,080 test requests before referral. These six pairs include errors a referral might catch.", 474)
    paragraph("Six questions about declined transfers were classified as declined card payments. Five about card arrival were classified as requests for a delivery estimate. An agent would need to read the request to distinguish these cases.")
    paragraph("<b>Proposed check.</b> Show the agent the leading alternatives and let the agent override the suggestion. Separately test whether a screen for unsupported requests catches questions like the two above. Neither control has been evaluated here.")

    start("Verification", "Trace a decision back to the saved rows")
    paragraph(f"Start in projects/banking-intent-atlas in the {link(repo, 'portfolio repository')}. The public files include two predictions per test request. Their row identifiers let a reviewer compare both models on exactly the same questions.", large)
    subhead("Check the release without retraining")
    commands("node test_ui.mjs\npython -m http.server 8000 --bind 127.0.0.1 --directory showcase")
    paragraph("Node checks counts and interface events. The second command serves the explorer at http://127.0.0.1:8000/. It replays saved decisions and selected licensed examples.")
    table([["Evidence in outputs/", "What the record establishes"],
           ["split_manifest.csv.gz", "Row identity, partition and normalized fingerprint for each retained request."],
           ["predictions.csv.gz", "6,160 model and request pairs with labels, confidence and referral flags. No message text."],
           ["policy_lock.json and metrics.json", "The model and cutoffs were locked before test scoring. The paired comparison uses bootstrap seed 1730."],
           ["independent_audit.json", f"All {len(V['checks'])} checks passed, including joins to the test rows, F1 and interval calculations, and source hashes."]],
          [189, 323])
    paragraph("The audit uses separate Python and SQLite checks. At cutoff 0 both models accept all 3,080 test requests. At 1.01 both accept none. The file compressed_evidence.json records hashes of the original CSVs.", note)
    subhead("Refit both models in a new directory")
    paragraph("Activate Python 3.12 and choose a new output folder. The helper downloads public inputs, fits on CPU, scores, audits and builds reports. The last command classifies text locally. No paid inference service is needed.")
    commands('python -m pip install -r requirements.txt\npython reproduce.py --output ../banking-intent-reproduction\ncd ../banking-intent-reproduction\npython pipeline.py predict --text "My card has not arrived yet"')
    paragraph(f"Both classifiers used L2 logistic regression with C = 4, the lbfgs solver and a 1,000-iteration cap. TF-IDF took {training['lexical']['iterations']} iterations and MiniLM took {training['semantic']['iterations']}. The fixed penalty can act differently across feature sets.")
    paragraph("The original run reported 13,021 vectors in 22.5 seconds with four CPU threads and no rows at the token limit. The public files omit that timing log. Treat this as a single reported run. The release review checked the stages separately without a second full run of the wrapper.", note)

    start("Next decision", "What would justify a routing pilot?")
    paragraph("With MiniLM, 325 requests went to review, compared with 929 for TF-IDF. A shorter queue would help only if the extra work from incorrect routes stayed manageable. The benchmark records neither staff time nor rerouting costs.", large)
    subhead("Proposed pilot with an agent confirming each route")
    paragraph("<b>Define the boundary first.</b> Agree which requests belong in each queue and which should be marked unsupported. Record the maximum tolerable error rate and available review capacity before seeing results.")
    paragraph("<b>Collect new evidence.</b> With permission, sample a later period or a different institution. Have staff label requests independently of the suggestions. Compare the two fixed policies and a separate screen for unsupported requests on those same messages.")
    paragraph("<b>Decide what would change the recommendation.</b> Track wrong labels among suggestions, unsupported requests that pass the screen and time spent reviewing or rerouting requests. If a reduction in review work comes at an unacceptable cost in wrong routes, retain human classification.")
    subhead("Where the benchmark stops")
    paragraph("No timestamps, customer groups or institution identifiers support a test across time or customers. Exposure to related text during pretraining cannot be excluded. Other languages, changing queues, adversarial messages, live privacy safeguards and deployment costs remain untested. The study supports no automated banking action or claim of realized savings.")
    subhead("Sources and credits")
    paragraph("[1] Casanueva et al. (2020). " + link("https://aclanthology.org/2020.nlp4convai-1.5/", "Efficient Intent Detection with Dual Sentence Encoders") +
              ". " + link("https://github.com/PolyAI-LDN/task-specific-datasets", "PolyAI BANKING77") +
              ", CC BY 4.0. The examples, original labels and derived results use this source. Page 2 documents training exclusions. The authors have not endorsed the study.", note)
    paragraph("[2] Sentence Transformers. " + link("https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2", "all-MiniLM-L6-v2 model card and ONNX weights") +
              ", Apache 2.0. Model weights are downloaded separately. The source manifest records dataset and model revisions and SHA-256 hashes.", note)
    paragraph("[3] Guo, Pleiss, Sun and Weinberger (2017). " + link("https://proceedings.mlr.press/v70/guo17a.html", "On Calibration of Modern Neural Networks") +
              ". ICML. The calibration step follows the paper's temperature scaling approach.", note)
    paragraph("James N. Jean IV defined the portfolio objective. ChatGPT Codex substantially assisted protocol design, implementation, execution, verification, writing and presentation. This independent portfolio study makes no claim of professional NLP tenure or a new method. Original work follows the portfolio's copyright terms. Third-party rights remain with their owners.", note)

    # Keep each argument on one page. Fail visibly if a later edit exceeds the text area.
    # Binary PDF streams also reduce exposure to newline conversion on Windows checkouts.
    prior_encoding = rl_config.useA85
    try:
        rl_config.useA85 = 0
        pdf = Canvas(str(WEB / "Banking_Intent_Atlas.pdf"), pagesize=(612, 792),
                     pageCompression=1)
        pdf.setTitle("Banking Intent Atlas | When should support review a request?")
        pdf.setAuthor("James N. Jean IV")
        pdf.setSubject("Supervised routing of English support requests on BANKING77")
        for number, (section, items) in enumerate(pages, 1):
            pdf.setFillColor(teal)
            pdf.rect(left, 750, 4, 12, fill=1, stroke=0)
            pdf.setFont("Helvetica-Bold", 9.6)
            pdf.drawString(left+12, 752, "BANKING INTENT ATLAS")
            pdf.drawRightString(left+width, 752, section.upper())
            pdf.setStrokeColor(hairline)
            pdf.line(left, 744, left+width, 744)
            pdf.line(left, 49, left+width, 49)
            pdf.setFillColor(muted)
            pdf.setFont("Helvetica", 9)
            pdf.drawString(left, 31, "James N. Jean IV   /   Banking Intent Atlas")
            pdf.drawRightString(left+width, 31, f"Page {number} of {len(pages)}")

            measured = [(item, gap, item.wrapOn(pdf, width, 680)) for item, gap in items]
            room = 670 - sum(size[1] for _, _, size in measured)
            space = min(1.4, room / sum(gap for _, gap, _ in measured))
            if space < .67:
                raise ValueError(f"Page {number} needs more room before rendering.")
            y = 725
            for item, gap, (w, h) in measured:
                y -= h + gap*space
                item.drawOn(pdf, left+(width-w)/2, y)
            pdf.showPage()
        pdf.save()
    finally:
        rl_config.useA85 = prior_encoding
    # Keep adjacent table rows together in Markdown.
    lines = []
    for value in narrative:
        if lines and not (value.startswith("|") and lines[-1].startswith("|")):
            lines.append("")
        lines.append(value)
    text = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).replace("\n\n|---", "\n|---")
    (O / "paper_text.md").write_text(text + "\n", encoding="utf-8")

def web_data():
    conn=sqlite3.connect(ROOT/'data/atlas.sqlite'); texts=dict(conn.execute("SELECT row_id,text FROM queries WHERE split='test'"));conn.close()
    byid={r['row_id']:{} for r in P}
    label_index={s:i for i,s in enumerate(LABELS)}
    for r in P:byid[r['row_id']][r['model']]=r
    compact=[]
    for rid,models in sorted(byid.items()):
        a,b=models['lexical'],models['semantic']
        compact.append([int(rid.split('_')[1]),label_index[a['truth']],label_index[a['prediction']],round(float(a['confidence']),8),label_index[b['prediction']],round(float(b['confidence']),8)])
    selected=[]
    for mode in ['accepted_error','referred','correct']:
        candidates=[r for r in P if r['model']=='semantic' and ((mode=='accepted_error' and r['accepted']=='1' and r['correct']=='0') or (mode=='referred' and r['accepted']=='0') or (mode=='correct' and r['correct']=='1'))]
        candidates.sort(key=lambda r:(-float(r['confidence']),r['row_id']))
        for r in candidates[:8]:
            text=texts[r['row_id']]
            if re.search(r'\b\d{5,}\b|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|https?://',text):continue
            selected.append({'kind':mode,'text':text,'truth':r['truth'],'prediction':r['prediction'],'confidence':float(r['confidence']),'runner_up':r['runner_up'],'runner_up_probability':float(r['runner_up_probability']),'third':r['third'],'third_probability':float(r['third_probability'])})
    obj={'labels':LABELS,'rows':compact,'examples':selected,'frozen':{k:L['models'][k]['threshold'] for k in ['lexical','semantic']},'selected':L['selected_before_test'],'metrics':{k:{x:M[k][x] for x in ['accuracy','macro_f1','top3','referral']} for k in ['lexical','semantic']},'ood_probes':json.loads((O/'ood_probes.json').read_text())}
    (WEB/'evidence.json').write_text(json.dumps(obj,separators=(',',':')),encoding='utf-8')
    manifest={p.name:{'bytes':p.stat().st_size,'sha256':sha256(p.read_bytes()).hexdigest()} for p in WEB.iterdir() if p.is_file()}
    (O/'presentation_manifest.json').write_text(json.dumps(manifest,indent=2))

if __name__=='__main__':
    charts();paper();web_data()
    print(json.dumps({'paper':str(WEB/'Banking_Intent_Atlas.pdf'),'web_bytes':sum(p.stat().st_size for p in WEB.iterdir() if p.is_file())}))
