# Can AI Chatbots Change Policy Attitudes?

**A proposed survey experiment: is talking with an AI chatbot more persuasive than reading a static AI-written message, when the arguments are the same?**

> Individual research proposal for **Columbia University QMSS GR5010** (Fall 2026).
> 📄 Full proposal slides: [`proposal_slides.pdf`](proposal_slides.pdf)

This is a research design, not a finished study. No data has been collected. The repo contains the design, the analysis plan, and a power analysis in Python that checks the proposed sample size.

---

## Research question

> Holding the arguments constant, is a conversation with an AI chatbot more persuasive than reading a static AI-written message about the same policy?

| Independent variable | Dependent variable | Setting |
|---|---|---|
| Delivery mode: control, static AI text, or AI conversation | Policy support: 3-item index on a 0–100 scale, measured before and after | NYC residents' views of Manhattan congestion pricing ($9 peak toll since Jan 2025) |

## Why this question

Recent studies show that AI-written messages can shift policy attitudes (Bai et al., 2025) and that AI *conversations* persuade even more than static AI messages (Hackenburg et al., 2025). But in those studies the chat condition also delivers **more information**: a static message is about 200 words, while a conversation runs about 7 turns and 9 minutes. Interactivity and information arrive bundled together, so we can't tell which one does the persuading.

This design separates the two by giving both treatment arms **the same four arguments**.

## Hypotheses

- **H1:** A static AI message raises policy support relative to control.
- **H2:** Holding arguments constant, an AI conversation raises support more than a static AI message.
- **H0:** Post-treatment support does not differ across the three conditions.

## Design

A three-arm online survey experiment, recruited on Prolific with an NYC ZIP-code screener.

```
Recruit → Pre-test → Randomize → Treatment → Post-test → 1-week follow-up
```

| Arm | What respondents see |
|---|---|
| **Control** | Neutral text on NYC transit history |
| **Static AI text** | A persuasive text with the 4 arguments, labeled as written by an AI |
| **AI conversation** | 3–5 turns with a chatbot limited to the same 4 arguments |

**The four arguments, identical in both treatments:** less congestion · cleaner air · subway funding · evidence from London and Stockholm

## Analysis plan

One row per respondent, analyzed with OLS adjusting for baseline support:

$$\text{Post} = \beta_0 + \beta_1 \cdot \text{Static} + \beta_2 \cdot \text{Chat} + \beta_3 \cdot \text{Pre} + \text{Controls} + \varepsilon$$

- **H1:** β₁ > 0   **H2:** β₂ > β₁
- **Controls:** age, gender, education, party, ideology
- **Exploratory moderators:** drives into Manhattan, transit use, AI use, trust in AI
- **Process measures:** number of turns, time on task, argument recall, attention check

## Power analysis

[`power_analysis.py`](power_analysis.py) checks whether the planned sample is large enough, in two ways: an analytic minimum detectable effect, and a simulation that runs the planned OLS model on 1,000 simulated experiments.

![Power curve](figures/power_curve.png)

| Sample | Smallest detectable difference | Simulated power for H2, if true chat advantage = 3 pts | … = 5 pts |
|---|---:|---:|---:|
| **150 per arm** (N = 450, planned) | ≈4.9 points | 0.39 | 0.81 |
| **400 per arm** (N = 1,200) | ≈3.0 points | 0.81 | 1.00 |

*Assumes α = .05 (two-sided), 80% power and residual SD ≈ 15 points. All data are simulated.*

**Takeaway:** the planned 450 respondents can detect a 5-point chat advantage, but prior work suggests the true gap may be closer to 3 points. A null result on H2 at N = 450 could therefore be a Type II error; about 1,200 respondents would be needed to detect a 3-point gap reliably.

```bash
pip install -r requirements.txt
python power_analysis.py
```

## Biggest threat to validity, and how the design handles it

The chatbot adapts in real time and may bring in **new facts**, which would reopen the information gap the design is trying to close. Four safeguards:

1. **Constrain:** the system prompt limits the AI to the 4 arguments and forbids new facts.
2. **Audit:** code every transcript for claims and flag off-script content.
3. **Recall test:** if both groups recall the same arguments but hold different attitudes, extra information is not the explanation.
4. **Robustness:** control for word count and time on task.

## Feasibility

About **4 weeks** and roughly **$3,000**: Qualtrics with an embedded LLM chat via API, Python for analysis, 450 respondents at $4 each (20 minutes at $12/hour), plus the Prolific platform fee, the follow-up wave, and API costs. Minimal-risk IRB review with consent and a balanced debrief.

## Limitations and next steps

| Limitation | Next step |
|---|---|
| 150 per arm may miss a 3-point effect | With more funding, 400 per arm (N = 1,200, ≈$8,000) |
| 42% of NYC voters already back the toll, so supporters have little room to move | Stratify by baseline support; report effects among non-supporters; test both directions |
| Limiting the AI to 4 arguments may feel rigid and understate the chat effect | Allow flexible explanation without new facts; pilot first |

## References

- Bai, H., Voelkel, J. G., Muldowney, S., Eichstaedt, J. C., & Willer, R. (2025). LLM-generated messages can persuade humans on policy issues. *Nature Communications*, 16, 6037. https://doi.org/10.1038/s41467-025-61345-5
- Hackenburg, K., Tappin, B. M., Hewitt, L., Saunders, E., Black, S., Lin, H., Fist, C., Margetts, H., Rand, D. G., & Summerfield, C. (2025). The levers of political persuasion with conversational artificial intelligence. *Science*, 390(6777). https://doi.org/10.1126/science.aea3884
- Kalla, J. L., & Broockman, D. E. (2020). Reducing exclusionary attitudes through interpersonal conversation: Evidence from three field experiments. *American Political Science Review*, 114(2), 410–425. https://doi.org/10.1017/S0003055419000923
