import os
import streamlit as st
from reader import analyze_listing

st.set_page_config(page_title="House Listings Finder", layout="wide")
st.title("House Listings Finder")
st.caption("Describe what you want (or a house you are selling) to get 1-2 matching sample listings.")

api_key = st.sidebar.text_input(
    "Gemini API Key (optional if set in .env)",
    type="password",
)

with st.form("house_sale_form"):
    text = st.text_area(
        "Enter your house preferences or property details",
        placeholder="Example: 3-bedroom family house with a large garden and 2-car garage around $350,000.",
    )
    sent = st.form_submit_button("Generate Listings")

if sent:
    if not text.strip():
        st.warning("Please enter your house preferences or property details first.")
    elif not (api_key or os.getenv("API_KEY") or os.getenv("GEMINI_API_KEY")):
        st.error("Please enter your Gemini API key in the sidebar or set API_KEY in .env.")
    else:
        with st.spinner("Finding matching listings..."):
            result = analyze_listing(text, api_key=api_key or None)

        st.info(result.search_summary)
        cols = st.columns(len(result.listings))
        for col, item in zip(cols, result.listings):
            with col:
                with st.container(border=True):
                    st.subheader(item.title)
                    st.caption(f"{item.property_type.title()} | {item.neighborhood}")
                    m1, m2, m3 = st.columns(3)
                    m1.metric("Price", f"${item.price_usd:,}")
                    m2.metric("Beds / Baths", f"{item.bedrooms} / {item.bathrooms:g}")
                    m3.metric("Area", f"{item.area_sqft:,} sqft")
                    st.write("**Move-in Ready:**", "Yes" if item.move_in_ready else "Needs work")
                    st.write(item.description)
                    st.write("**Highlights:**")
                    for h in item.highlights:
                        st.write(f"- {h}")
