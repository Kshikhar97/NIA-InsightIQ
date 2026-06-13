# ---------------------------------------------------
# AI Risk Assessment Engine
#
# Uses:
# - Website analysis
# - Trust score
# - Domain information
#
# Generates:
# - Executive assessment
# - Strengths
# - Concerns
# - Recommendations
# ---------------------------------------------------

from ai.gemini_client import (call_gemini_with_fallback)

from ai.prompts import (risk_assessment_prompt)


def generate_risk_assessment(
    summary,
    trust_data,
    website_content
):

    response = call_gemini_with_fallback([

        {
            "role": "system",
            "content":
            "You are a professional cyber risk analyst."
        },

        {
            "role": "user",
            "content":
            risk_assessment_prompt
            + "\n\nSUMMARY:\n"
            + summary
            + "\n\nTRUST DATA:\n"
            + str(trust_data)
            + "\n\nWEBSITE CONTENT:\n"
            + website_content[:8000]
        }
    ])

    return response.choices[0].message.content