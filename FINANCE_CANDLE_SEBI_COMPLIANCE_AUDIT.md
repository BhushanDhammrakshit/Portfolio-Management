# Finance Candle: SEBI and Financial Advertising Compliance Audit

**Audit date:** 9 December 2026  
**Scope:** Read-only inspection of repository code, templates, API routes, services, data integrations, billing, and public marketing content.  
**Primary repository evidence:** Flask application under `application/`, Android app under `android-app/`, and project documentation.

> This is a risk assessment, not a legal opinion or a determination that the application is compliant. Indian securities-law classification depends on substance and on how a feature is presented and distributed.

## Executive Summary

**Overall assessment: Potentially regulated activity detected; compliant with substantial modifications required; professional Indian securities-law review required.**

Finance Candle is more than a passive information or charting platform. The repository contains:

- Intraday **BUY / SELL / STRONG BUY / STRONG SELL / HOLD** classifications and entry, stop-loss, and target prices.
- Swing breakout output with **entry, stop, target, risk/reward, and A+/A/B grades**.
- A stock-level AI endpoint that returns **action**, **target_price**, **stop_loss**, **upside_pct**, and imperative “what to do” content.
- A F&O gap-forecast service that predicts **GAP UP / GAP DOWN** and records accuracy.
- A mutual-fund goal endpoint that, based on goal, horizon, risk, and monthly amount, returns an asset allocation and fund categories.
- An “Idea of the Day” feature that selects a named stock and generates an entry/risk note.
- A paid subscription and 7-day Elite trial.
- Email campaigns describing “live picks,” “top breakout setups,” and “tomorrow's picks.”

The presence of a disclaimer does not cure a function that distributes security-specific, actionable trade or investment output. The highest-risk features are the intraday trade plan, stock-specific AI action, swing entry/stop/target output, F&O direction forecasts, and personalized mutual-fund goal allocation.

The application can potentially operate as a neutral market-information and portfolio-analytics platform without SEBI registration, but **the current implementation should not be advertised or publicly offered as implemented** until the high-risk outputs are removed or limited and the relevant legal classification is confirmed.

## Regulatory Risk Table

| Feature / Module | File / API / Page | Regulatory Concern | Applicable Regulation | Risk Level | Recommended Action |
|---|---|---|---|---|---|
| Intraday scanner classifications and trade plans | `application/routes/intraday_api.py` `/api/intraday/scan`; `application/templates/intraday.html` | Security-specific BUY/SELL signals plus entry, stop, and target | IA 2013, RA 2014, 2024 association restrictions | **CRITICAL** | Remove live BUY/SELL labels and trade plans or obtain IA/RA advice and necessary registration; retain neutral indicators only |
| Swing scanner and breakout plan | `application/services/swing_scanner.py`; `application/services/swing_tools.py`; `/api/swing-tools/breakouts`; `/api/intraday/swing-scan` | Ranked setups, grades, entry, stop, target, measured upside | IA 2013, RA 2014 | **CRITICAL** | Remove buy candidates and trade-plan fields; show generic pattern observations without entry/exit recommendations |
| Stock AI holding analysis | `application/routes/stock_analysis_api.py` `/api/stock_analysis`; `application/templates/portfolioAnalysis.html` | User holding-specific action, target, stop-loss, imperative next action | IA 2013, RA 2014 | **CRITICAL** | Remove action/target/stop-loss and permit only generic educational factual summaries; legal review required |
| Fundamentals AI thesis | `application/routes/fundamentals_api.py` `/api/fundamentals/ai` | AI-generated equity thesis, 12-month bull/base/bear targets | RA 2014, IA 2013 | **CRITICAL** | Remove target prices and recommendation language; rename and constrain output to educational data interpretation |
| Fundamentals screener | `application/routes/fundamentals_api.py` `/api/fundamentals/screener` | Curated minimum-score list is labelled internally as Top Picks; not currently public because admin-only | RA 2014 if externally distributed | **HIGH** | Keep disabled; do not expose to subscribers or campaign copy as stock picks |
| F&O gap forecast | `application/services/fno_gap_forecast.py`; `/api/fno-gap-forecast/*` | Security-specific next-day GAP UP/GAP DOWN prediction with accuracy tracking | RA 2014, IA 2013, 2024 association restrictions | **CRITICAL** | Remove directional predictions and per-stock forecasts or obtain IA/RA registration and compliant disclosures |
| Idea of the Day | `application/services/ai_tools.py` `idea_of_the_day()`; `/api/ai-tools/idea-of-day` | Daily named-stock selection with thesis, why now, entry/risk note | IA 2013, RA 2014 | **CRITICAL** | Remove or replace with a generic lesson/indicator example not tied to a named security |
| Mutual-fund goal recommendation | `application/services/mf_advisor.py` `/api/mutual-funds/ai/goal` | Uses user goal, horizon, risk, and amount to generate asset allocation and monthly split | IA 2013; mutual-fund rules may separately apply | **HIGH** | Obtain product-specific legal review; remove asset allocation and monthly-split recommendation or limit to neutral education |
| Mutual-fund portfolio analysis | `application/services/mf_advisor.py` `/api/mutual-funds/ai/analyze` | User-specific holding portfolio, concentration observations, illustrative allocation | IA 2013 | **HIGH** | Review as potentially personalized advice; constrain to descriptive portfolio metrics and risk explanations |
| Rule-based portfolio actions | `application/routes/advanced_analytics_api.py` “Trim”, “Reduce exposure”, “Add stocks” | Personalized portfolio comments can be actionable | IA 2013 | **HIGH** | Change to neutral observations or move to registered adviser workflow |
| Backtesting and win-rate statistics | `application/services/swing_tools.py` `swing_backtest()`; `/api/swing-tools/backtest` | Historical returns and win rate may be used as performance claims | RA 2014, SEBI advertisement rules, Consumer Protection/ASCI | **HIGH** | Add look-ahead, benchmark, period, fees, slippage and survivorship disclosures; avoid marketing claims |
| Pre-open/ORB and options scans | `application/routes/option_chain_api.py`; `application/routes/intraday_tools_api.py` | Directional market analytics; generally lower risk if non-specific and neutral | IA 2013/RA 2014 depending wording and outputs | **MEDIUM** | Keep educational; avoid named-stock calls, target/entry/exit fields, and performance framing |
| General stock screeners and fundamental facts | `application/routes/screener_api.py`; `application/routes/fundamentals_api.py` | Sorting/filtering can become recommendation if framed as picks | RA 2014/IA 2013 if distributed as a call | **MEDIUM** | Use neutral labels and broad user-selected filters; no “top picks” or ranked buy lists |
| Alerts for price, RSI, volume | `application/services/ai_tools.py`; `/api/ai-tools/alerts` | User-configured alerts are tools, not platform recommendations | Likely low regulatory risk | **LOW** | Require clear educational framing and avoid generated buy/sell wording |
| Broker holding imports | `application/routes/broker_api.py` Fyers/Dhan/Upstox | Imports holdings; no trade execution found | Broker licensing/data-use rules separate from SEBI IA/RA | **MEDIUM** | Confirm OAuth/data licensing and that access tokens are not persisted contrary to provider terms |
| Portfolio tracking and P&L | `application/routes/route.py`; `application/routes/user_routes.py` | Personal information and portfolio analytics | IA 2013 risk only if recommendations are generated | **LOW** |
| Market data and charting | `application/routes/stock_lookup_api.py`; `application/routes/route.py`; TradingView route | Public market information/charting | Low, subject to redistributor license and delayed-data terms | **LOW** | Preserve delayed-data labels and provider attribution |
| Razorpay subscription billing | `application/routes/billing.py`; `application/services/razorpay_gateway.py` | Paid access increases commercialization risk if coupled to recommendations | IA 2013/RA 2014; consumer and e-commerce rules | **HIGH** | Separate neutral SaaS pricing from any registered advisory workflow; add consumer terms/refund implementation |
| Marketing and Meta Pixel | `application/templates/landing.html`; `_meta_pixel.html` | Facebook/Instagram securities-category and misleading-content risk | Meta ads policies; Indian law/ASCI | **HIGH** | Remove unsupported “picks,” “edge,” and prescriptive language; complete verification and restricted-category review |
| Disclaimers and Terms | `application/templates/acceptTerms.html` | A useful disclosure exists, but it is insufficient for actual actionable features | SEBI/consumer/advertising rules | **HIGH** | Rewrite to specific feature limitations and publish standalone Privacy, Refund, and Risk policies |

## Feature-by-Feature Analysis

### 1. Intraday Scanner

**Evidence**

`application/routes/intraday_api.py` computes RSI, MACD, EMA, VWAP, Bollinger Bands, volume, and assigns `STRONG BUY`, `BUY`, `HOLD`, `SELL`, or `STRONG SELL`. It creates a security-specific `plan` containing `entry`, `stop`, `target`, direction, and risk/reward.

The endpoint returns security names, price, signal, setup type, and trade plan, and aggregates counts of buy/sell/hold results. The intraday template presents the information to authenticated users.

**Risk**

The output is action-oriented for particular securities and includes precise execution parameters. This resembles either investment advice or a research recommendation, not merely a chart. Paid access strengthens the regulatory concern.

**Registration assessment**

If distributed broadly or commercially as an actionable recommendation, this creates a material argument for SEBI Investment Adviser or Research Analyst registration. A disclaimer does not change the substantive output. The result should be legally reviewed before continuing.

**Risk reduction**

Remove the current labels and plan fields. A safer implementation would preserve values such as RSI and VWAP, but label them “technical observations,” provide no named-security recommendation, and avoid entry, stop, target, and buy/sell verdicts.

### 2. Swing Scanner and “Top Picks”

**Evidence**

`application/services/swing_scanner.py` scores named securities, grades setups as `A+ SETUP`, `A SETUP`, `B SETUP`, `WATCH`, or `AVOID`, and calculates entry, stop, target, target percent, and reward/risk.

`application/services/swing_tools.py` calculates a 3-year backtest, trade entries/exits, win rate, profit factor, and strategy versus buy-and-hold returns.

**Risk**

This is a curated stock-selection and trade-plan workflow. It is not generic education merely because it is described that way. Historical backtesting can be misleading if presented without method, costs, slippage, sample size, and benchmark caveat.

**Registration assessment**

The features resemble research/recommendation activity and could require RA registration, while user-specific use could also create IA risk.

**Risk reduction**

Do not rank or present named stocks as buy candidates. Return neutral conditions, pattern definitions, and an explicit indicator not linked to a recommendation. Publish methodology and avoid win-rate marketing.

### 3. Per-Stock AI and Fundamentals AI

**Evidence**

`application/routes/stock_analysis_api.py` sends the user's stock quantity, purchase price, current price, and P&L to an AI system. The prompt requires `STRONG BUY`, `BUY`, `ACCUMULATE`, `HOLD`, `REDUCE`, `BOOK PROFIT`, `SELL`, or `STRONG SELL`, along with target price and stop-loss.

The deterministic fallback repeats this logic based on P&L. If P&L is positive or negative, it generates a stock-specific action and price levels.

The fundamentals AI prompt asks for 12-month target prices and a thesis. It labels the result informational in the prompt, but the response can still be security-specific research.

**Risk**

These features use real portfolio context and produce personalized or quasi-personalized action-oriented results. They are the clearest IA/RA candidates in the repository.

**Registration assessment**

Legal review should treat these endpoints as requiring IA or RA registration unless the entire workflow is redesigned and independently confirmed by counsel.

**Risk reduction**

Remove portfolio P&L-based actions. Restrict the AI to explaining reported metrics, disclosing that no trade is proposed. Remove target, stop-loss, confidence, and imperative next-action fields.

### 4. F&O Gap Forecast

**Evidence**

`application/services/fno_gap_forecast.py` assigns named F&O stocks a next-session bias of `GAP UP`, `GAP DOWN`, or `FLAT`. It combines OI buildup and price/momentum. `gap_history` records predictions and evaluates them against subsequent opens.

**Risk**

This is a securities-specific prediction of a future directional move. Even though presented as a forecast, it is close to an options/trading signal and could constitute research or an advisory recommendation in context.

**Registration assessment**

High risk for RA. It may also create IA risk if delivered with the user's portfolio or used as a trading recommendation.

**Risk reduction**

Remove named-stock forecasts and historical direction grading from subscriber output. Generic OI and open-interest education can be retained if no next-session stock-specific prediction is shown.

### 5. Mutual-Fund Goal Advice

**Evidence**

`application/services/mf_advisor.py` accepts goal, horizon, risk, and monthly amount and asks for an asset allocation, fund categories, and monthly split.

**Risk**

This is based on user financial circumstances and asks for a recommendation-like allocation. Although the output excludes specific scheme names in the prompt, category-level allocation can still be personalized advice.

**Registration assessment**

This feature should be treated as potentially regulated investment advisory activity. Mutual-fund distribution or execution rules may create separate requirements as well.

**Risk reduction**

Remove monthly amount-derived split and allocation recommendations. Provide a risk-education page with sample allocations clearly labelled as examples unrelated to the user's circumstances.

### 6. Portfolio Analytics

**Evidence**

The advanced portfolio API gives concentration, downside, stress-scenario, and VaR/CVaR metrics. It also generates direct actions such as `Trim <stock>`, `Reduce exposure to <sector>`, `Review <stock>`, and `Add stocks from new sectors`.

**Risk**

The calculation is useful portfolio analytics, but action phrases based on the user's actual holdings move it toward advice.

**Registration assessment**

Medium-to-high IA risk, especially for paid subscribers.

**Risk reduction**

Replace imperative actions with neutral observations, percentages, definitions, and educational caveats. Do not tailor a required action to the named holding.

### 7. Idea of the Day and Email Digest

**Evidence**

`application/services/ai_tools.py` selects a named stock from a scan and prepares an entry/risk note. `application/services/email_templates.py` describes:

- `This week's top breakout setups`
- `live picks for each scanner`
- `opening range breakout picks for F&O stocks`
- `ORB Scanner runs live at 9:20 AM — don't miss tomorrow's picks`

**Risk**

These are the clearest marketing signals that the product distributes trading ideas. The email copy can support an implied recommendation even where the underlying screen is marketed as a tool.

**Registration assessment**

High IA/RA risk and significant Meta rejection risk.

**Risk reduction**

Remove “picks,” “top setups,” “live picks,” “tomorrow's picks,” and “edge” from public and subscriber marketing. Describe the content as a list of technical conditions or a research calendar.

### 8. Data, Broker, and Trading Execution

**Evidence**

The broker module imports Fyers, Dhan, and Upstox holdings. It stores access tokens in memory rather than Azure storage. The repository does not show order-placement endpoints or a feature that executes trades. Broker data import is separate from trade execution.

**Risk**

Broker integration is a market-data/account-data workflow and may trigger provider API terms, OAuth security, data redistribution limitations, and KYC/privacy obligations. It does not itself demonstrate SEBI broker execution.

**Risk reduction**

Obtain written provider authorization for use of holdings and market data, rotate/revoke tokens correctly, document data retention, and confirm that no execution API is enabled.

## Marketing Compliance Report

### Exact Findings in Repository

| Location | Current wording or behavior | Concern | Compliant Alternative |
|---|---|---|---|
| `landing_components.html` — Hero | “Market analysis built for day and swing traders” | Neutral if used for tools, but Meta may classify it as financial services | “NSE market-data and technical-analysis workspace” |
| `landing_components.html` — Feature Grid | “Rank the strongest intraday setups”; “RSI/MACD/etc.” | “Strongest setups” can imply stock-selection quality | “Display technical conditions across a user-selected NSE universe” |
| `landing_components.html` — AI Assistant | “Ask about a stock, a scan result or your whole portfolio” | May imply personalized advice | “Explore indicator explanations and portfolio metrics for research” |
| `plans.py` — Pro features | “Intraday scanner — Swing 10–15% picks” | Directly claims percentage picks | “Swing technical-analysis and breakout scanning tools” |
| `landing_components.html` — FAQ | “Do you give investment advice? No...” | Useful disclosure; however, it conflicts with existing action-oriented features | Continue only after high-risk features are removed; name affected endpoints |
| `email_templates.py` — Weekly Swing | “Top breakout setups”; “live picks for each scanner”; “View Swing Setups” | Security-recommendation and alert language | “Weekly technical-condition digest”; “Review breakout conditions” |
| `email_templates.py` — Weekly Intraday | “ORB scanner picks”; “don't miss tomorrow's picks” | Actionable trading-prompt language | “ORB data digest”; “Review historical and live market conditions” |
| `email_templates.py` — Investor | “MF Advisor — see if any mutual fund rebalancing is due” | Personalized rebalancing due/need | “MF portfolio metrics and diversification observations” |
| `landing.html` — Pixel | `ViewContent` with `content_category: 'subscription'` | It is not deceptive itself, but data categorization should match Meta verification | Continue after restricting target audience and financial category as required |
| `_meta_pixel.html` | Meta Pixel ID and registration/start-trial events | Ads and data-sharing require consent/transparency where applicable | Publish consent controls and Meta data-processing disclosures |

### Meta Advertising Assessment

Finance Candle should be evaluated for Meta's Special Ad Categories or restricted financial-products and services category. The exact classification depends on Meta's current ad-review system and the final ad copy and landing page.

**Likely required checks**

- Beneficiary and payer verification for the Meta advertiser and the party paying for the ads.
- India-specific restricted-financial advertisement review.
- Submission of evidence of SEBI status if the product is represented as regulated advisory/research.
- Disclosure that the advertiser is not a broker or adviser if that is true.
- Landing page, terms, and app-store/product pages consistent with the ad.
- Avoidance of guaranteed return, profit, win-rate, success, and urgency claims.

**Ad rejection risk without changes**

- “Picks,” “setup,” “edge,” “tomorrow's picks,” and “market timing” language.
- Recommending or implying particular stocks or mutual-fund products.
- Promising or implying returns or better-than-market performance.
- Backtest or accuracy claims that do not identify method and limitations.
- Financial personalization or portfolio recommendations.
- Missing standalone legal documents and missing business identity details.

## Website Content and Disclaimer Audit

### Existing Terms

`application/templates/acceptTerms.html` states that Finance Candle is not a SEBI-registered adviser or research analyst and that content is informational only.

**Positive elements**

- Explicitly says all content is informational.
- Warns that the user is responsible for investment decisions.
- States that market investments are subject to risk.
- States that past performance is not indicative of future results.

**Gaps**

- It is an acceptance flow, not a complete Terms of Use agreement.
- It does not specify governing law, jurisdiction, limitation of liability, eligibility, account termination, or data rights with enough specificity.
- It does not identify the legal entity, registered address, contact details, GST/company registration if applicable, or a consumer grievance channel.
- The footer links Privacy, Refund, and Disclaimer to the Terms page or a broad risk section; there are no standalone routes/content for separate policies.
- It does not describe market-data provider rights and data limitations by provider.
- It does not provide feature-specific risk disclosures for trade signals, AI, backtesting, F&O, gap forecasts, or mutual-fund recommendations.
- It contains a disclaimer but is attached to features that are still potentially actionable.

### Missing Policies

No standalone repository content was found for:

- Privacy Policy
- Refund/Cancellation Policy
- Risk Disclosure
- Cookie Consent/Meta Pixel disclosure
- Business identity/physical grievance address
- SEBI registration disclosure, if registration is obtained
- RA/IA service terms and record-retention/dispute procedures, if registration is obtained

## Documentation Gaps

1. Add a standalone Privacy Policy covering account data, portfolio holdings, broker OAuth data, AI prompts, RAG/news, Meta Pixel, cookies, retention, deletion, and cross-border processing.
2. Add a standalone Refund and Cancellation Policy consistent with Razorpay billing behavior.
3. Add a standalone Risk Disclosure covering equities, F&O, options, leverage, derivatives, backtesting, and AI-generated outputs.
4. Add a terms document identifying the legal entity, address, support email, governing law, arbitration/dispute mechanism, and consumer grievance details.
5. Add provider-specific market-data attribution and delayed-data terms.
6. Add a data-sharing and consent notice for Meta Pixel.
7. If registration is pursued, add the SEBI registration number, scope of service, fee schedule, complaint policy, principal officer, and updated dispute/redressal process in every relevant legal document.
8. Add disclaimers to all backtests that show in-sample period, trade costs, slippage, survivorship, benchmark, and out-of-sample status.

## Recommended Changes

### Must Fix Before Advertising

1. Disable or remove intraday BUY/SELL/HOLD labels and entry/stop/target plans.
2. Disable swing trade plans, named-stock grades, and 10-15% landing-page claims.
3. Disable stock-holding AI actions, target prices, stop-losses, and imperative what-to-do output.
4. Disable F&O GAP UP/GAP DOWN predictions and related stock-level “picks.”
5. Disable or redesign Idea of the Day.
6. Remove paid marketing of mutual-fund goal allocations until registration scope is reviewed.
7. Remove the email phrases “picks,” “top setups,” “live picks,” “tomorrow's picks,” “top breakout setups,” and “don't miss.”
8. Publish standalone Privacy, Refund, Risk, and Terms documents; do not route all four links to the same generic Terms page.
9. Insert business identity, contact, grievance, governing-law, and data-sharing details.
10. Complete Meta restricted-advertising/verification requirements for the final brand and beneficiary.

### Must Fix Before Public Launch

1. Remove or clearly contain personalized portfolio “Trim/Reduce/Add/Review” actions.
2. Redesign the mutual-fund goal endpoint as non-personalized category education.
3. Add explicit risk, methodology, and uncertainty disclosures to every automated output.
4. Re-label “Top Picks” and ranking internals so they cannot become subscriber-facing recommendations.
5. Validate broker OAuth scope and provider redistribution terms.
6. Add a visible refund/cancellation workflow consistent with the published policy.
7. Confirm consent and cookie disclosures for Meta Pixel and all analytics.

### Recommended Improvements

1. Create an educational template for technical indicators that uses fictional or clearly historical examples.
2. Move all post-condition outputs to neutral words: “observed,” “at/beyond threshold,” “historical,” “possible pattern,” “risk metric.”
3. Improve AI guardrails: prohibit stock names, buy/sell verbs, target prices, stop-losses, and imperative investment actions.
4. Add model limitations to AI output: no real-time execution, no data completeness guarantee, no suitability assessment.
5. Publish backtest methodology and date ranges.
6. Add audit logs and moderation for high-risk features.
7. Consider counsel review of Android app content for the same features.

### Features Requiring Legal Assessment

- Stock-specific AI action and target/stop-loss
- Intraday and swing trade plans
- F&O next-day gap forecasts
- Idea of the Day
- Mutual-fund goal/portfolio recommendations
- Personalized portfolio trim/reduce actions
- Paid newsletters or alerts
- Use of influencer, affiliate, or testimonial marketing
- 2024 and 2026 association restrictions and social-media disclosures

## Third-Party and Data Integration Assessment

- **Dhan:** holdings OAuth/import and refresh-token operations exist. No order-placement logic was found.
- **Fyers:** holdings OAuth/import and holdings API operations exist.
- **Upstox:** OAuth and market-data token flow exists.
- **Razorpay:** paid checkout and plan activation exist.
- **Yahoo/yfinance:** market and historical data, with the code noting availability/licensing may vary.
- **TradingView-style charting:** TV route and chart files are present; provider/redistribution entitlement should be verified.
- **Meta Pixel:** initialized and tracks page views, registration, trial, and custom login/logout events.

This audit found no evidence that Finance Candle places trades for users. That is favorable for broker registration classification, but it does not remove IA/RA risk for content and recommendations.

## Final Business Assessment

1. **Can Finance Candle operate as currently implemented without SEBI registration?**

   It can operate only with material risk and should not be considered safe until the high-risk features are removed or redesigned. The present intraday, swing, stock-AI, F&O, and goal-based mutual-fund outputs create a credible IA/RA classification risk.

2. **Can it advertise the current services through Meta in India?**

   Not confidently. The current stock-pick, trade-plan, email, and backtest/accuracy features are likely to trigger restricted-category and misleading-content review. Meta also requires applicable beneficiary/payer and business verification.

3. **Which features are safe to promote as financial education?**

   Neutral charting, market snapshots, delayed index data, portfolio P&L and concentration metrics, user-selected filters, and explanations of RSI/MACD/VWAP can be promoted only if they contain no named-security calls, return promises, or imperative actions.

4. **Which features may require IA or RA registration?**

   The intraday signal/trade-plan endpoint, swing stock scan, stock-AI action/target/stop, fundamentals thesis/targets, F&O gap forecasts, Idea of the Day, and mutual-fund personalized allocation/goal recommendation are the strongest candidates.

5. **Which features should be modified, restricted, or removed?**

   Remove or disable the actionable features before launch/advertising. Restrict portfolio metrics to neutral observations. Keep user-configured alerts. Remove stock-pick email copy.

6. **What disclosures should be added?**

   Standalone Terms, Privacy, Refund, and Risk documents; business identity and grievance contact; feature-specific AI/backtesting/market-data/F&O limitations; and a non-registration disclosure repeated wherever relevant.

7. **What should be completed before Facebook/Instagram campaigns?**

   Counsel assessment, feature removal/redesign, clean and consistent landing-page copy, standalone policies, beneficiary/payer setup, Meta category/verification review, consent and Pixel disclosure, and a full ad creative review.

## Official Regulatory and Policy Sources

The following are official primary sources for the regulatory framework. The exact wording and amendments should be checked directly on the SEBI publication date for the campaign launch.

- SEBI Investment Advisers regulations and rules: https://www.sebi.gov.in/legal/regulations.html
- SEBI Investment Advisers main page: https://www.sebi.gov.in/sebiweb/other/OtherAction.do?doRecognisedFpi=yes&intmId=19
- SEBI Research Analysts resources: https://www.sebi.gov.in/sebiweb/other/OtherAction.do?doRecognisedFpi=yes&intmId=16
- SEBI circulars and notifications: https://www.sebi.gov.in/sebiweb/home/HomeAction.do?doListing=yes&sid=1&ssid=8&smid=0
- SEBI press releases and notices: https://www.sebi.gov.in/media/press-releases.html
- SEBI investor advisories and education: https://www.sebi.gov.in/investor.html
- SEBI investor grievance redressal (SCORES): https://scores.sebi.gov.in/
- SEBI Act, 1992: https://www.indiacode.nic.in/handle/123456789/1395
- Consumer Protection Act, 2019: https://legislative.gov.in/actsoflegislaturefromtheyear/consumer-protection-act-2019
- Consumer Protection (E-Commerce) Rules, 2020: https://consumeraffairs.nic.in/consumer-protection
- ASCI Advertising Code: https://ascionline.in/advertising-code/
- ASCI self-regulatory guidance: https://ascionline.in/
- Meta Advertising Standards: https://transparency.meta.com/policies/ad-standards/
- Meta financial products and services advertising: https://www.facebook.com/business/help/185999881985278
- Meta Special Ad Categories and restricted categories: https://www.facebook.com/business/help/2303647281371686
- Meta personalized ad and restricted-content help: https://www.facebook.com/business/help/168535077544419
- Meta Account Verification / advertising restrictions: https://www.facebook.com/business/help/975570072950669

### 2024 Association Restrictions and February 2026 Social-Media Rules

The repository does not contain evidence of whether Finance Candle has entered a regulated association or whether the February 2026 requirements apply to its exact distribution model.

The 2024 SEBI restrictions on regulated entities associating with unregistered persons should be checked against:

- Any broker, exchange, RA, IA, or regulated intermediary relationship.
- Influencer or affiliate promotions.
- Referral, co-marketing, sponsorship, or compensation arrangements.
- Social-media administrators and community managers who receive or distribute finance content.

The exact text, effective date, scope, and disclosure format of any February 2026 social-media requirement must be confirmed against the final official SEBI notification/circular in force on the campaign date. Until verified by Indian securities counsel, no person should state in advertisements that the February 2026 requirement is satisfied.

## Limitations

This audit is repository-based and does not verify live production configuration, database content, third-party terms, Meta account status, or actual public pages not represented in source. It also does not review content outside the repository or contracts with brokers, exchanges, market-data vendors, or affiliates.
