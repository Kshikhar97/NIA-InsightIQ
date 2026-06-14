# ---------------------------------------------------
# Prompt Library
#
# Stores all Gemini prompts in one location.
#
# Easier to tune prompts without touching logic.
# ---------------------------------------------------

system_prompt = """
You are an expert business analyst.

Analyze website content and provide a structured report.

If information is not available, write 'Not Found'.
"""

user_prompt_prefix = """
Analyze the website content thoroughly.

First determine what type of website it is. Possible categories include:
- Company / Business
- E-commerce
- Blog
- News
- Educational
- Government
- Nonprofit
- Personal Portfolio
- Documentation
- Community / Forum
- Other

# Industry

Identify the primary industry or domain of the website.

Examples:
- Automotive
- Banking & Finance
- Insurance
- Healthcare
- Education
- Information Technology
- E-commerce
- Manufacturing
- Real Estate
- Travel & Hospitality
- Media & Entertainment
- Government
- Nonprofit
- Telecommunications
- Consulting
- Energy & Utilities
- Logistics & Supply Chain
- Other

Then generate a structured report tailored to the website type.

Include the following sections:

# Website Type
Identify the most likely category of the website.

# Industry
Identify the primary industry or business domain the website belongs to.

# Purpose
Explain the primary purpose and goals of the website.

# Target Audience
Who is this website intended for?

# Key Topics
List the main topics, products, services, categories, or content areas covered.

# Important Information
Summarize the most important information a visitor should know.

# Navigation Insights
Describe the major sections, pages, products, services, or resources discovered from the website content.

# Key Features
Highlight unique capabilities, offerings, strengths, or differentiators.

# Products and Services
If applicable, list products, services, plans, solutions, or offerings with short descriptions.
If not applicable, state "Not Applicable".

# Contact Information

- Contact information will be displayed separately by the application.
- Do not create a Contact Information section in your response.

# Business Insights
If this is a company/business website, provide:
- Value proposition
- Customer segments
- Competitive advantages

Otherwise state "Not Applicable".

# Content Insights
If this is a blog, news, educational, documentation, or content-focused website, provide:
- Main themes
- Content focus
- Noteworthy resources
-Do not display sections that are not relevant to the website type.

# Executive Summary
Provide a concise summary in 5-10 bullet points.

# Analysis Confidence

Format exactly:

Confidence Level: High

Reason:
<one concise sentence>

Important:

- Be factual and avoid assumptions.
- Base analysis only on the provided website content.
- Use clean markdown formatting.
- Use the section headings exactly as specified.
- Do not repeat sections.
- Do not generate duplicate content.
- If information is unavailable, write "Not Found".
- Only include sections relevant to the website type.
- Generate each section exactly once.

Website Content:

"""

knowledge_pack_prompt = """
Create a BUSINESS KNOWLEDGE PACK.

Include exactly:

# Company Name

# Founded Year

# Headquarters

# Leadership

# Company Overview

# Industry

# Business Model

# Products and Services

# Target Customers

# Value Proposition

# Key Features

# Competitors

# Growth Opportunities

# Risks

# SWOT Analysis

# Investor Summary

# Frequently Asked Questions

Generate as much useful business intelligence as possible.

If information is unavailable write:
Not Found.
"""

competitor_prompt = """
Identify the top 5 direct competitors.

Return ONLY valid JSON.

Format:

[
  {
    "name":"Company Name",
    "website":"https://website.com",
    "reason":"short explanation"
  }
]

Do not return markdown.
Do not return explanations.
Only JSON.
"""

risk_assessment_prompt = """
You are a senior business risk analyst.

Using the business knowledge pack and trust signals,
evaluate the website.

Return ONLY these sections:

# Executive Assessment

Provide a concise professional assessment.

# Strengths

List the strongest trust indicators.

# Concerns

List any concerns or missing signals.

# Recommendation

Provide a final recommendation regarding
the credibility of the website.
"""

comparison_prompt = """
You are a senior competitive intelligence analyst.

The FIRST company in the provided data is the PRIMARY company.

All remaining companies are competitors.

Generate a professional executive-level competitive intelligence report.

IMPORTANT:

* Do NOT generate report titles.
* Do NOT generate dates.
* Do NOT generate "Prepared For".
* Do NOT generate "Prepared By".
* Start directly with the Executive Summary.
* Use markdown formatting throughout.
* Keep tables clean and easy to read.
* Use concise business language.

For every comparison matrix:

1. Always display both the status indicator and the supporting value.

# Use indicators as informational status markers, not as quality ratings.

✅ = Strongly Evident / Clearly Available

⚠️ = Partially Evident / Limited Information Available

❌ = Not Evident / Not Detected During Analysis

# Always explain the reason beside the indicator.

2. Never display only the indicator.

3. Every cell must contain:
[Indicator] + [Brief Supporting Value]

4. Keep values concise and business friendly.

====================================================

# Executive Summary

Provide:

* Overall market overview
* Key competitors
* Primary company position
* Key strengths
* Key risks
* Major opportunities

====================================================

# Service Comparison Matrix

Create a markdown table comparing major services and capabilities.

Use business-friendly service categories actually identified from the companies.

After the matrix provide:

## Service Analysis

Briefly explain:

* Which company has the broadest service portfolio
* Which company is most specialized
* Service gaps
* Competitive advantages

====================================================

# Trust Comparison Matrix

Compare:

* Trust Score
* Domain Age
* Contact Information
* Leadership Information
* Careers Presence
* Privacy Policy
* Social Presence
* Business Locations
* Corporate Information

Use the indicator system.

After the matrix provide:

## Trust Analysis

Briefly explain:

* Most trustworthy company
* Trust strengths
* Missing trust signals
* Credibility observations

====================================================

# SWOT Comparison Matrix

IMPORTANT:

Each SWOT cell MUST contain a single sentence.

Maximum 15 words per cell.

Do NOT use:
- Bullet points
- Line breaks
- Numbered lists

Every SWOT cell must be one concise sentence only.

Example:

| Company | Strengths |
| Renault | Strong SUV portfolio and nationwide dealer network |

Keep entries concise.

After the matrix provide:

## SWOT Insights

Explain:

* Which company has the strongest position
* Biggest risks
* Growth opportunities
* Strategic observations

====================================================

# Competitive Positioning

Explain how each company is positioned in the market.

Include:

* Target customers
* Differentiators
* Specializations
* Market perception

====================================================

# Strategic Recommendations

Focus ONLY on the PRIMARY company.

Provide:

* Competitive threats
* Opportunities
* Areas for improvement
* Recommended strategic actions

====================================================

# Detailed Company Profiles

Create a dedicated subsection for every company.

For each company include:

## Company Name

### Overview

### Key Services

### Strengths

### Weaknesses

### Competitive Advantage

### Market Position

Keep information practical and business focused.

You are generating insights for NIA InsightIQ.

Maintain an executive consulting style.
"""
