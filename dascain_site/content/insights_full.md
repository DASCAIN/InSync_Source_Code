# Three Rulebooks, One Model Team: MAS, the EU AI Act and SR 26-2 Compared 

SR 11-7 has been replaced, Singapore's AI guidelines start in October 2027, and Europe's highrisk rules for credit scoring now land in December 2027. Here's how bank model teams can prepare once instead of three times. 



If your model-risk policy still opens with "in line with SR 11-7", it's time for a quiet edit. 

On 17 April 2026, the US Federal Reserve issued SR 26-2, "Revised Guidance on Model Risk Management". It "supersedes and replaces" SR 11-7, the 2011 letter that shaped model-risk practice for fifteen years, along with SR 21-8. The OCC issued the same guidance as Bulletin 2026-13 and, on the same day, rescinded its 1997 bulletin on credit scoring models. 

Meanwhile, two other rulebooks moved. Singapore's regulator finalised its AI risk guidelines in October 2026, and Europe pushed back the start date for its high-risk AI obligations. 

I've spent 12+ years in data and banking analytics, including credit risk at HDFC Bank and time at AU Small Finance Bank, and I co-founded DASCAIN, a Singapore AI company for BFSI. For model teams that work across markets, the question is simple: _do we really need three separate governance programmes?_ 

My short answer: no. But you do need to know where the three rulebooks differ, because the differences are exactly where duplicated work, and gaps, creep in. 

## First, the names and dates 

If you're still comparing MAS and the EU AI Act with SR 11-7, the US side of that comparison is out of date. The right US reference is **SR 26-2** , and SR 11-7 is now its predecessor. 

Timing matters too. As of December 2026, these rules are not all "in force" in the same way: 

- **US, SR 26-2:** in effect since **17 April 2026** . 

- **Singapore, MAS Guidelines on AI Risk Management:** issued **7 October 2026** , taking effect **7 October 2027** . 

- **EU AI Act, high-risk obligations for Annex III systems:** now apply from **2 December 2027** , after the delay was adopted. 

_Three rulebooks, three start dates, and one model team that still has to explain its credit model on a Tuesday afternoon._ 

## Singapore: MAS sets expectations, with a phased runway 

MAS published its Guidelines on Artificial Intelligence Risk Management for Financial Institutions on 7 October 2026 (press <u>release).</u> 

The runway is phased. Under paragraph 1.8 of the Guidelines, firms should meet Sections 3 and 4 (AI oversight; key AI risk management systems, policies and procedures) from **7 October 2027** , and Sections 5 and 6 (AI life cycle controls; AI capability and capacity) by **7 October 2028** . 

A few points matter for model teams: 

- **The scope is wide.** MAS defines AI around systems that derive outputs "through learned premises", and it expressly includes generative AI and AI agents. 

- **Traditional models can count.** In its response to feedback, MAS listed machine learning "such as logistic regression and gradient boosting" among illustrative in-scope techniques. A classic scorecard may therefore fall under these guidelines. 

- **Risk decides the depth.** MAS says explainability and fairness controls "may be more relevant" for uses such as credit 

- scoring, and that formal independent validation is an important expectation for high-risk uses. 

- **You stay accountable for vendor AI.** MAS says firms "remain accountable for AI used in the services they deliver, including AI developed, operated or provided by third parties". 

- **No new committee required.** MAS said firms don't need a dedicated AI committee if existing governance gives adequate oversight. 

## Europe: the EU AI Act, with a later deadline for credit scoring 

The EU's Digital Omnibus on AI, <u>Regulation (EU) 2026/1744, entered into force on</u> **27 July 2026** (Commission <u>announcement). It moved the application date for high-risk obligations covering Annex III systems from 2 August 2026 to</u> **2 December 2027** . For high-risk AI embedded in products under Annex I, the date is **2 August 2028** . 

Credit scoring is squarely in scope. <u>Annex III, point 5(b)</u> covers AI systems "intended to be used to evaluate the creditworthiness of natural persons or establish their credit score", with an exception for systems used to detect financial fraud. 

Three provisions deserve a model team's attention, all in the <u>AI Act text:</u> 

- **Article 6(3):** an Annex III system that doesn't pose a significant risk of harm may fall outside the high-risk category, but it "shall always be considered to be high-risk" if it profiles natural persons. 

- **Article 27:** deployers of creditworthiness and credit-scoring systems must carry out a fundamental rights impact assessment. 

- **Article 86:** people affected by decisions based on Annex III high-risk systems have a right to an explanation. 

Unlike SR 26-2, the EU AI Act is binding law for the systems it covers. A later deadline is breathing room, not a reason to shelve the work. 

## United States: SR 26-2 replaces SR 11-7, and leaves GenAI out 

SR 26-2 keeps the core ideas model-risk teams know well: effective challenge, conceptual soundness, outcomes analysis, ongoing monitoring, a model inventory, and validation of vendor products. It is principles-based. The guidance says it "does not set forth enforceable standards or prescriptive requirements", and it is "expected to be most relevant to banking organizations with over $30 billion in total assets". 

The biggest change for AI teams is scope. The SR 26-2 guidance states: "Generative AI and agentic AI models are novel and rapidly evolving. As such, they are not within the scope of this guidance." Its principles apply to "traditional statistical and quantitative models and non-generative, non-agentic AI models". 

So the idea that GenAI brings extra oversight holds for Singapore, where MAS covers GenAI and agents directly. In the US, the main model-risk guidance explicitly excludes generative and agentic AI, which leaves banks to set those controls themselves. 



## Where the three overlap 

Strip away the legal form, and the three rulebooks keep coming back to the same controls: 

- **Know what you have.** An inventory of models and AI systems, with owners and risk ratings. 

- **Challenge before use.** Independent validation or review, scaled to risk. 

- **Watch after launch.** Ongoing monitoring for drift and performance decay. 

- **Explain decisions.** Strongest where models affect customers, such as credit. 

- **Own your vendors.** Accountability doesn't move to the provider. 

## One documentation pack, mapped three ways 

Here's a practical way to avoid building three parallel programmes. Keep one evidence pack per model or AI system, and map each section to the relevant expectations: 

- **Inventory and purpose:** what the model does, who owns it, how material it is, and which jurisdictions it touches. **Development and data:** design choices, data sources, and known limitations. 

- **Validation and effective challenge:** who reviewed it, what they tested, and what they found. 

- **Explainability and customer impact:** reason codes, explanations, and, for EU credit scoring, the fundamental rights 

- impact assessment. 

- **Monitoring:** metrics, thresholds, and escalation paths. 

- **Third-party assurance:** vendor documentation, testing on your own data, and compensating controls. 

- **A separate GenAI and agent lane:** prompts, responses, model versions, access controls and human oversight, 

- governed by your own policy where SR 26-2 doesn't reach. 

The pack doesn't change by country. The mapping does. That's the difference between one well-run programme and three tired 

ones. 

## What I'd do before the 2027 deadlines 

Update every policy reference from SR 11-7 to SR 26-2. 

- Check whether your scorecards fall under the MAS AI definition. 

- Identify EU credit-scoring systems and start the Article 27 assessment early. 

- Put GenAI and agents under a governance lane of their own, especially for US operations. 

The deadlines are in late 2027, but documentation is rarely finished in the quarter it's due. Ask anyone who has prepared for a model audit. 

## Your turn 

1. **Has your team updated its model-risk policy from SR 11-7 to SR 26-2 yet?** 

2. **For banks operating across Singapore, Europe and the US, which rulebook is driving the most work right now?** 

3. **How is your institution governing generative and agentic AI, given that SR 26-2 leaves them out of scope?** 

Share your experience in the responses. Cross-border model governance is easier when teams compare notes. 

_I co-founded_ _<u>DASCAIN, a Singapore AI company working with banks and financial institutions. If this comparison was useful,</u> follow me here for more on AI governance, credit risk and model deployment in BFSI._ 

**Suggested Medium tags:** AI Governance · Model Risk Management · Banking · Artificial Intelligence · Regulation 

# Five Checks Before You Trust a Credit Scorecard in Production 

AUC tells you a scorecard can rank risk. It doesn't tell you whether it will hold up next quarter, in every segment, or in front of a declined applicant. Here are five checks that do. 



Every credit scorecard has a proud moment. Someone puts the AUC on a slide, the room nods, and the model is declared "good". 

I've worked in credit risk at HDFC Bank, spent time at AU Small Finance Bank, and done years of banking analytics at BTS. One principle I keep coming back to: a strong headline metric is where the review starts, not where it ends. 

AUC (or its close cousin, the Gini coefficient) measures how well a model ranks good borrowers above bad ones on the data it was tested on. That's useful. But it says nothing about whether next year's applicants look like last year's, whether the model works for thin-file customers, or whether you can explain a decline. 

Here are five checks beyond AUC: out-of-time stability, segment-level performance, drift monitoring, underwriter overrides, and reason codes. 

## Check 1: Out-of-time stability 

A random hold-out sample is drawn from the same period as your development data. Real applicants arrive later, in a different economy, with different marketing campaigns and sometimes different data sources. 

So test the scorecard on a later time window it has never seen. Compare rank-ordering and calibration between development and the out-of-time sample. 

Regulators expect this kind of reality check. The EBA Guidelines on loan origination and monitoring say institutions using automated models for creditworthiness assessment should regularly assess output quality with measures appropriate to the model's use, "including backtesting the performance of the model" (paragraph 54(c)). In the US, SR 26-2, which replaced SR 11-7 in April 2026, describes outcomes analysis as comparing model outputs with real-world outcomes. 

_A scorecard that looks brilliant on last year's data and average on this year's isn't a model. It's a memory._ 

## Check 2: Segment-level performance 

A portfolio-level AUC can hide weak spots. Split performance by the segments that matter for your business: thin-file and new-to-bank applicants, product types, channels, regions, and income bands. 

If the model ranks well overall but poorly for a segment you're actively growing, the headline number is flattering you. 

This one is practitioner good practice rather than a specific regulatory requirement. It does connect to fairness expectations, though. MAS notes that controls such as fairness "may be more relevant" for uses like credit scoring (MAS AI Risk <u>Management Guidelines, footnote 12), and the EBA expects policies for "detecting and preventing bias and ensuring the</u> quality of the input data" (paragraph 54(a)). 

## Check 3: Drift monitoring with PSI and Gini/KS 

Production is not a finish line. It's the start of a long monitoring job. 

Two families of metrics do most of the work: 

**Population Stability Index (PSI)** compares the distribution of scores or inputs now with the development period. It tells you whether the applicants have changed. 

**Gini and KS** track discriminatory power over time. They tell you whether the model still separates good from bad. 

MAS's AI Guidelines ask firms to define monitoring metrics and "acceptable performance thresholds", consider "tiered thresholds (e.g., early warning threshold levels)", and check for data drift, concept drift and overall model drift (paragraph 5.23(a)). 

One caution: the familiar PSI cut-offs of 0.1 and 0.25 are industry rules of thumb, not regulatory limits. Set thresholds that fit your portfolio, and write down why. 



## Check 4: Underwriter override rates 

Scorecards rarely decide alone. Underwriters approve some applicants the model declined, and decline some it approved. 

Overrides are not automatically a problem. Experienced underwriters sometimes see what the model can't. But the pattern matters: 

- **A rising override rate** can mean the model is missing something, or that policy and model have drifted apart. 

- **Overrides concentrated in one segment** can point to a segment-level weakness from Check 2. 

- **Override outcomes** tell you whether the humans are adding value. Track how overridden accounts actually perform. 

The EBA expects "control mechanisms, model overrides and escalation procedures within the regular credit decision-making framework" (paragraph 54(d)). It also expects credit data infrastructure to support "the tracking of policy deviations, exceptions and overrides (including credit/transaction rating or scoring overrides)" (paragraph 61). 

If you can't measure overrides, you can't tell whether your human layer is a safety net or a workaround. 

## Check 5: Reason codes and monotonic behaviour 

Sooner or later, a declined applicant asks why. Your scorecard needs an answer that makes sense. 

In the US, Regulation B, 12 CFR 1002.9(b)(2), says the statement of reasons for adverse action "must be specific and indicate the principal reason(s)". It adds that saying the applicant "failed to achieve a qualifying score" is insufficient. In the EU, Article 86 of the AI Act gives affected people a right to an explanation of certain decisions based on Annex III high-risk systems, which include credit scoring of natural persons. Those obligations apply from 2 December 2027. 

Monotonic behaviour helps here. If higher utilisation or more missed payments should mean higher risk, the scorecard should reflect that consistently. It's good practice rather than a regulatory mandate, but it makes reason codes far easier to defend. 

A real example shows why this matters even when nothing improper happened. In March 2021, the New York Department of Financial Services reported on its investigation into Apple Card. It "did not produce evidence of deliberate or disparate impact " <u>discrimination but showed deficiencies in customer service and transparency . One complainant said a customer service agent</u> "could not explain these algorithms or the basis for the difference in credit limits". A model can be fair and still fail the explanation test. 

## A note on timing 

These checks aren't only internal good practice anymore. MAS issued its AI Risk Management Guidelines on 7 October 2026, taking effect on 7 October 2027, and its illustrative list of in-scope AI includes logistic regression and gradient boosting. In the US, the OCC rescinded its 1997 credit scoring bulletin when it adopted SR 26-2. The expectations are being refreshed, so it's worth checking your validation pack against them. 

## The pre-production checklist 

Before a scorecard meets real applicants, ask: 

1. Does it hold up on a later time period? 

2. Does it perform in every segment that matters? 

3. Are PSI, Gini and KS monitored, with thresholds you've justified? 

4. Are overrides tracked, and do you know how they perform? 

5. Can you give a specific, sensible reason for every decline? 

If any answer is "not yet", the AUC can wait. 

## Your turn 

1. **Which of these five checks has caught a problem in a scorecard you worked on?** 

2. **How do you set PSI thresholds: rules of thumb, portfolio history, or something else?** 

3. **In your experience, are underwriter overrides a safety net or a sign the model needs work?** 

Tell me in the responses. I'd like to hear which check your credit committee argues about most. 

_I co-founded_ _<u>DASCAIN, a Singapore AI company working with banks and financial institutions on credit risk and AI. Follow</u> me here for more practical notes on models that have to survive production._ 

**Suggested Medium tags:** Credit Risk · Data Science · Banking · Machine Learning · Model Risk Management 

# Build vs Buy: Where Custom AI Pays Off in Banking 

Most banks buy AI. The real question isn't build or buy. It's which layers are commodities, and which ones carry your risk appetite, your data and your accountability. 



"Should we build or buy?" is one of those questions that sounds strategic in a steering committee and turns into a procurement spreadsheet by Friday. 

I've spent 12+ years in data and banking analytics, and I co-founded DASCAIN, a Singapore AI company for BFSI. From that seat, I've come to think the build-vs-buy debate is usually framed one level too high. Banks rarely build everything or buy everything. They buy some layers and build others. The skill is knowing which is which. 

## The market is buying, and buying more of the important stuff 

Start with the evidence. The Bank of England and FCA's 2026 survey on AI in UK financial services, published on 26 October 2026, found that **86%** of respondents use AI, up from 75% in 2024. 

Third-party AI is growing within that: 

- Third-party implementations accounted for **39%** of reported AI systems in 2026, up from 33% in 2024. 

- They made up **53%** of high-materiality AI systems, up from 35% in 2024. 

So "buy" is common even for important uses. MIT's Initiative on the Digital Economy also found that "most firms are buying " <u>AI as a service rather than building it themselves . The same piece reported that nearly 85% of banks had AI pilots in place,</u> while essentially none had reached deep integration, as of year-end 2025. 

Buying gets you started. It doesn't automatically get you to production value. 

## The catch: understanding and validation 

The same BoE/FCA survey shows where bought AI gets uncomfortable. **77%** of respondents relied on deep knowledge of internally developed systems, compared with **24%** for third-party systems. For third-party systems, 81% instead relied on vendor assurance and contractual arrangements. 

On governance challenges, **54%** selected applying model risk management principles to third-party or vendor-supplied models, and 49% selected overseeing third-party systems. 



Regulators are clear that outsourcing doesn't outsource accountability. MAS says firms "remain accountable for AI used in the <u>services they deliver, including AI developed, operated or provided by third parties". In the US, SR 26-2</u> notes that because vendor products can be proprietary, "banking organizations may not receive from the vendor the underlying code, data, or methodology". It still expects banks to understand a vendor model's conceptual soundness and performance. 

_You can buy the software. You can't buy your way out of explaining it to your regulator._ 

## What the big banks actually do 

Look at how large banks have approached generative AI, and a pattern appears. They often buy the foundation models and build the layer around them. 

- **JPMorganChase** describes its LLM Suite as "the firm's proprietary generative AI platform". Released in summer 2024, it reached 200,000 onboarded users within eight months. 

- **BNY** runs an internal AI platform, Eliza, that is "model agnostic by design". Its governance path from idea to working agent runs through "sixteen steps of review boards, compliance gates, and model risk evaluations". 

- **DBS and OCBC** executives argued in November 2026 that access to AI models is becoming "table stakes", with the lasting edge in data, institutional knowledge and integration. DBS group COO Derrick Goh described the aim as transforming how the bank works rather than applying "AI lipstick". 

None of these banks built a foundation model from scratch. What they built was the proprietary layer: secure access, data, workflows, controls and governance. 

## A decision framework: five questions 

Here's the framework I'd use for any AI use case in a bank. 

**1. Is this a commodity workflow or a differentiating one?** Document summarisation, meeting notes and generic coding help are broadly similar across banks. Off-the-shelf tools usually do these well. Buy. 

**2. Does the use case depend on your own risk appetite and portfolio?** Credit decisioning, early-warning systems, collections strategy and portfolio monitoring reflect your customers, your data and your risk tolerance. A generic model trained elsewhere may not reflect them. This is where custom work tends to pay off. 

**3. Can you validate it?** If a vendor won't share enough about code, data or methodology, ask how your validation team will challenge the model. Ask whether you can test it on your own data. MAS expects evaluation of third-party AI to focus on performance in the firm's own use cases, "including, where practicable, using the FI's own data". 

**4. What will you own?** Ownership of models, code and documentation reduces long-term lock-in and makes validation simpler. Even when you buy, negotiate for documentation, audit rights, and clarity on customisations. SR 26-2 expects customisations to vendor models to be documented and justified. 

**5. Can you test before you commit?** At DASCAIN, we favour fixed-scope prototypes so a bank can test the return on custom AI before committing to a full build. Think of it as a practical way to reduce uncertainty, not a guaranteed formula. MAS notes that pilots or phased rollouts can help collect representative data for evaluating third-party AI, which supports staged decisions more generally. 

## Buy, build, or blend? 

**Buy** when the workflow is common, the vendor is transparent enough to validate, and switching costs are manageable. 

- **Build** when the use case depends on proprietary data and risk appetite, and when owning the model and documentation materially improves validation and control. 

- **Blend** when you want vendor models for capability and your own layer for data, retrieval, workflow, controls and documentation. For many banks, this is the realistic answer. 

The wrong question is "build or buy?" The better one is "which layer gives us an advantage, and which layer must we be able to explain?" 

## Your turn 

1. **In your bank, which AI use cases are clearly "buy", and which deserve a custom build?** 

2. **When validating a vendor model, what's the hardest thing to get from the provider?** 

3. **Has a prototype ever changed a build-vs-buy decision for your team?** 

Share your view in the responses. I'm curious where practitioners draw the line. 

_I co-founded_ _<u>DASCAIN, a Singapore AI company that builds custom AI for banking, financial services and insurance. Follow</u> me here for more on AI strategy and MLOps in BFSI._ 

**Suggested Medium tags:** Banking · Artificial Intelligence · MLOps · Data Science · Fintech 

# GenAI Copilots in Banks: From Pilot to Production Safely 

A copilot that impresses in a demo still has to survive retrieval errors, prompt injection, audit questions and a risk committee. Here's how to design retrieval, evaluation, guardrails and human review so it can. 



Banking has no shortage of GenAI pilots. It has a shortage of copilots that risk teams are comfortable signing off. 

The numbers show the gap. MIT's Initiative on the Digital Economy reported that nearly 85% of banks had AI pilots in place, <u>while essentially none had reached deep AI integration, as of year-end 2025. Meanwhile, the Bank of England and FCA's 2026 AI survey</u> found that generative AI accounted for **56%** of reported AI systems. 

I've spent 12+ years in data and banking analytics, and I co-founded DASCAIN, a Singapore AI company for BFSI. The pattern I see is consistent: pilots prove that a copilot _can_ answer. Production requires proof that it answers correctly, safely, and in a way you can audit. 

Four design areas decide that: retrieval, evaluation, guardrails and human review. 

## 1. Retrieval: ground every answer, cite the source, respect access 

A copilot for policies or relationship managers is only as good as the documents it retrieves. If it answers from memory, it can sound confident and still be wrong. 

Good retrieval design has three parts: 

- **Grounding.** Answers come from approved, current documents, not the model's general knowledge. 

- **Citations.** Every answer points to the source passage, so a user or reviewer can check it. 

- **Access control.** The copilot should only retrieve documents the user is allowed to see. A retrieval system that ignores permissions can leak information politely and fluently. 

Morgan Stanley's experience shows how far retrieval can scale. Its team said they "went from being able to answer 7,000 <u>questions to a place where we can now effectively answer any question from a corpus of 100,000 documents", and over 98%</u> of advisor teams use its assistant. 

The quality of the source material matters as much as the technology. DBS group COO Derrick Goh put it neatly: "When 

<u>humans can't read it, you can be sure that it's not machine readable as well."</u> If your policy documents are outdated or contradictory, retrieval will surface that confusion faithfully. 

On access, MAS's <u>AI Risk Management Guidelines</u> say access to systems, training data, pipelines and configuration "should be strictly controlled and logged" (paragraph 5.23(d)). 

## 2. Evaluation: replace demo reviews with a harness 

A demo is a handful of friendly questions asked by people who want the pilot to succeed. That's not a test. 

An evaluation harness is a repeatable set of test questions with expected answers or grading criteria, run automatically whenever the system changes. It should cover: 

- **Accuracy and groundedness:** is the answer correct, and supported by the cited source? 

- **Refusals:** does the copilot say "I don't know" when the documents don't contain the answer? 

- **Compliance quality:** does it avoid advice or wording the bank can't stand behind? 

- **Regression:** did a model update, prompt change or new document quietly break something that worked last week? 

Morgan Stanley "implemented an evaluation (eval) framework to test every AI use case before deployment", with advisors 

and prompt engineers grading answers. It also runs "daily testing with a regression suite of sample questions" to support compliance quality. 

_If the only evaluation your copilot has passed is a demo, it hasn't been evaluated. It has been applauded._ 

Red-teaming belongs here too: deliberately probing the system with adversarial questions before someone else does. 



## 3. Guardrails: retrieval is not a security control 

It's tempting to assume that grounding answers in trusted documents makes a copilot safe. It helps with accuracy. It doesn't solve security. 

<u>OWASP's guidance on prompt injection</u> notes that techniques like retrieval-augmented generation and fine-tuning "do not fully mitigate prompt injection vulnerabilities". A retrieved document can itself carry malicious instructions. MAS lists prompt injection among the security risks associated with generative AI. 

Practical guardrails include: 

Input and output filtering, including checks for sensitive data. 

- Least-privilege access for the copilot and any tools it can call. 

- Treating retrieved content as data, not as instructions. 

- Monitoring and logging, so unusual behaviour can be spotted and investigated. 

On deployment, our approach at DASCAIN is to run the copilot inside the bank's own cloud environment or VPC, with full 

audit logs. That's one useful control among several, not a cure-all. Security concerns are clearly a big factor: in the BoE/FCA survey, information-security and operational-resilience concerns were the most prominent constraint on third-party AI, cited by 40% of respondents. 

Audit logs deserve special attention. MAS says enhanced documentation for generative AI or AI agents could include "logging prompts and model responses, together with applicable model versions and reasoning processes used". 

## 4. Human review: keep a person where the risk is 

Most banks already keep humans in the loop. In the BoE/FCA survey, 80% of respondents reported having AI agents deployed for decision support, where agents recommend and humans decide. Only 2% reported agents with broad autonomy. 

The leading deployments follow the same logic: 

- At Morgan Stanley, "advisors review and adjust AI-generated outputs before finalizing them". 

- At BNY, a payments "digital employee" submits corrected payments for a human to review, and a client-inquiry agent queues drafts for review by a human manager. 

MAS expects stronger human oversight for higher-risk uses and recognises decision-deferral mechanisms, where the system escalates to a human. For high-risk AI, it says firms should consider "kill switches" or override mechanisms. 

Design review so it's realistic. Route low-confidence or high-impact answers to people, show reviewers the citations, and make it easy to reject or edit. A review step that nobody has time to do properly is a control on paper only. 

## What risk-team sign-off looks like 

Before a copilot goes to production, I'd want to see: 

Grounded answers with citations, and access controls that match user permissions. 

- An evaluation harness with results, including refusal and regression tests. 

- Guardrails tested against prompt injection, plus logging of prompts, responses and model versions. 

- A defined human review path, escalation rules and a way to switch the system off. 

Named owners for monitoring after launch. 

One regulatory note: in the US, <u>SR 26-2, which replaced SR 11-7 in April 2026, says generative and agentic AI models "are</u> 

not within the scope of this guidance". That makes your internal standards even more important. 

## Your turn 

### 1. **What's holding your bank's GenAI copilots back from production: accuracy, security, evaluation or** 

### **governance?** 

2. **How does your team test copilots today: structured evals, red-teaming, or mostly manual review?** 

3. **Where should human review sit for internal copilots versus customer-facing ones?** 

Share your experience in the responses. The path from pilot to production is easier when teams compare what actually worked. 

_I co-founded_ _<u>DASCAIN, a Singapore AI company working with banks and financial institutions. Follow me here for more on</u> generative AI, governance and production ML in BFSI._ 

**Suggested Medium tags:** Generative AI · Banking · Artificial Intelligence · AI Governance · MLOps 

