from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate,Paragraph,Table,PageBreak,Preformatted
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont('F','C:/Windows/Fonts/arial.ttf'))
S=getSampleStyleSheet()
for s in S.byName.values(): s.fontName='F'
S['BodyText'].fontSize=9; S['BodyText'].spaceAfter=5
P=lambda t,s='BodyText':Paragraph(t,S[s])
H=lambda t:P(t,'Heading2')
def T(rows,w=None): return Table([[P(str(c)) for c in r] for r in rows],colWidths=w,style=[('GRID',(0,0),(-1,-1),.4,'#999999'),('VALIGN',(0,0),(-1,-1),'TOP')])
f=[P('CFO memo: Zippto night delivery','Title'),
P('<b>Decision:</b> do not expand night delivery, and end the night free-delivery offer. Stop or restructure nights in Gurugram and Hyderabad. Keep Bengaluru and Mumbai for a time-boxed 8-week trial with a delivery fee, and close them too if margin per order is still negative.'),
H('Evidence'),
P('1. <b>Night orders lose money.</b> Contribution margin is −₹21.52 per night order against +₹97.17 by day. Each night order carries about ₹70 of store cost. A store needs about 47 orders a night to break even and averages about 33. By city: Hyderabad −₹52.14, Gurugram −₹50.65, Mumbai −₹9.41, Bengaluru −₹1.77.'),
P('2. <b>The free-delivery lift faded.</b> Night orders per assigned user rose 14.9% over 8 weeks, but the weekly lift fell from 36.6% in week 1 to about 0% in week 8. Night margin per assigned user was ₹12.48 lower (95% CI ₹10.80 to ₹14.16).'),
P('3. <b>No clear spillover into the day.</b> Day orders per user differed by +1.0% (p = 0.28), which is not statistically clear. Total margin per assigned user was ₹7.46 lower (95% CI ₹1.16 to ₹13.77, p = 0.02).'),
H('Risks'),
P('• The experiment only compares free delivery with paid delivery. Everyone had night delivery, so it cannot show whether nights themselves build a habit. The 85.7% night repeat rate is descriptive, not causal.'),
P('• Eight weeks is short. Charging a fee may reduce orders, which would raise store cost per order. Closing nights may lose some customers.'),
P('• Margin excludes refunds, following the cost sheet. Including them at 22% makes nights about ₹2.84 per order worse.'),
PageBreak(),H('The 12 answers')]
A=['316,981','Bengaluru ₹32,123,771.74; Mumbai ₹29,164,027.49; Gurugram ₹17,017,372.66; Hyderabad ₹16,815,852.52','16.89%','Night ₹475.08; day ₹575.30','Night 80.31%; day 66.58%','Night −₹21.52; day ₹97.17','Hyderabad (−₹52.14)','85.72%','Night 2.719%; day 1.810%','3,702','102,224','Free delivery 0.7467 (15,754 / 21,098); control 0.6501 (13,589 / 20,902); lift +14.9%']
f.append(T([['Q','Answer']]+[[i+1,a] for i,a in enumerate(A)],[30,420]))
f+=[H('Data quality'),T([['Issue','Rows','Fix'],['Duplicate rows (same order, sometimes in UTC and IST)','3,702','Convert time and city first, then SELECT DISTINCT: 340,249 → 336,547'],['Test orders (is_test)','900 after dedup','Removed: 336,547 → 335,647'],['Non-standard city spellings','102,359 raw','Mapped to 4 cities'],['UTC timestamps (legacy_pos)','102,224 raw','+5:30. Without this, 17,710 raw rows get the wrong night/day label'],['Refunds as negative rows (ID ends -R)','10,005','Linked to the original order; all matched'],['Cancelled orders','8,661','Excluded; 316,981 delivered remain']],[190,75,185]),
H('Unit economics'),P('Net revenue = 22% × (GMV − discount) + delivery fee. Subtract rider cost by hour, ₹7 packaging and, at night, ₹2,300 per night-enabled store per night. Night per order: revenue ₹113.71 − rider ₹58 − packaging ₹7 − store ₹70.23 = −₹21.52.'),
T([['Hour band','Bengaluru','Gurugram','Hyderabad','Mumbai'],['00-04','−1.77','−50.65','−52.14','−9.41'],['04-10','98.01','97.75','97.38','97.36'],['10-16','98.86','98.79','97.53','98.29'],['16-22','97.25','98.38','98.04','97.77'],['22-24','88.85','90.26','91.37','90.41']]),
H('Experiment (free delivery vs control, since launch)'),P('Randomisation looks sound: group sizes (p = 0.34), city mix (p = 0.49), pre-launch orders (p = 0.83) and pre-launch GMV (p = 0.53) show no significant difference. All assigned users are included. Intervals are 95% (Welch).'),
T([['Metric','Free','Control','Difference (95% CI)','p'],['Night conversion','21.53%','21.18%','+0.35 points (−0.43 to 1.14)','0.38'],['Night orders / user','0.747','0.650','+0.097 (0.067 to 0.126)','<0.001'],['Night AOV (per converter)','₹473.89','₹474.34','−0.45 (−6.45 to 5.56)','0.88'],['Night margin / user, before store cost','₹27.82','₹40.30','−12.48 (−14.16 to −10.80)','<0.001']]),
P('Store cost is fixed, so it is left out of the arm comparison. AOV is conditional on ordering at night. Novelty: lift in weeks 1-4 was 22.4% and in weeks 5-8 was 7.5%; the drop is significant (p &lt; 0.001). Weekly lift %: 36.6, 27.2, 12.0, 14.4, 10.2, 12.5, 7.5, −0.0.'),
H('Bonus'),P('Day ordering: no significant effect of free delivery (see memo). Forecast: a straight-line trend on 8 weekly totals gives about 3,436, 3,384, 3,332 and 3,281 night orders for the next 4 weeks (roughly ±177). It assumes the offer and store network stay unchanged.'),
H('Queries')]
f.append(Preformatted(open('sql/02_questions.sql').read().replace('CASE WHEN','\n CASE WHEN'),S['Code'],maxLineLength=85))
f+=[H('AI judgment'),P('AI (Claude) profiled the data and drafted the SQL, analysis, dashboard and this report.'),P('One place it was wrong: its first refund check joined refunds to orders on order_id as written, so all 10,005 looked unmatched. Refund IDs carry a -R suffix; after removing it, all matched.'),P('How I checked it: I re-ran analysis.py on my laptop and compared the forecast with the report. On the live dashboard I checked the delivered order count and the night margin per order.ANJU: write what you re-ran and verified yourself]')]
SimpleDocTemplate('outputs/report.pdf',leftMargin=60,rightMargin=60,topMargin=40,bottomMargin=40).build(f)

