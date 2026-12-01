"""Small presentational helpers. Prefer Streamlit widgets over extra HTML boxes."""

from __future__ import annotations

import streamlit as st

def page_header(kicker: str, title: str, lede: str) -> None:
    st.markdown(f'<div class="sdrp-kicker">{kicker}</div>', unsafe_allow_html=True)
    st.markdown(f"# {title}")
    st.markdown(f'<p class="sdrp-lede">{lede}</p>', unsafe_allow_html=True)


def disclaimer(compact: bool = False) -> None:
    text = (
        "This is a preliminary machine-learning risk estimate for education. "
        "It is not a diagnosis, screening programme, or treatment recommendation."
    )
    if not compact:
        text += " Discuss symptoms and laboratory results with a qualified clinician."
    st.markdown(f'<div class="sdrp-callout warn">{text}</div>', unsafe_allow_html=True)


def missing(message: str) -> None:
    st.error(message)
    st.page_link("app.py", label="Back to overview")


def metric_strip(items: list[tuple[str, str]]) -> None:
    cols = st.columns(len(items))
    for col, (label, value) in zip(cols, items):
        with col:
            st.metric(label, value)


def chip(text: str, kind: str = "ok") -> str:
    return f'<span class="sdrp-chip sdrp-chip-{kind}">{text}</span>'
