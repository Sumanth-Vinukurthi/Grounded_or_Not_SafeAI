import streamlit as st

from checker import check


st.set_page_config(page_title="Groundedness Checker")
st.title("Groundedness Checker")

with st.form("groundedness"):
    reference = st.text_area("Reference policy", height=180)
    answer = st.text_area("Answer to check", height=140)
    use_llm = st.checkbox('Use Gemini judge')
    submitted = st.form_submit_button("Check claims", type="primary")

if submitted:
    if not reference.strip() or not answer.strip():
        st.warning("Enter both a reference policy and an answer.")
    else:
        try:
            with st.spinner("Checking claims…"):
                result = check(reference, answer, judge="llm" if use_llm else "rules")
        except Exception:
            if use_llm:
                st.error("The Gemini check failed. Check the Vertex AI configuration and try again.")
            else:
                st.error("The rule-based check failed.")
        else:
            st.subheader(result["verdict"])
            st.caption("Gemini judge" if result.get("judge") == "llm" else "Rule-based judge")
            for claim in result["claims"]:
                st.markdown("**" + claim["verdict"] + "**")
                st.text(claim["claim"])
                if claim["evidence"]:
                    st.caption("Supporting passage")
                    st.text(claim["evidence"])
                elif claim["closest_reference"]:
                    st.caption("Closest reference passage")
                    st.text(claim["closest_reference"])
