
import requests
import streamlit as st

# Backend URL for Render deployment
API = "https://backend-u48d.onrender.com"
#nothing
# 8501: Streamlit UI port
# Backend is running on Render port 8000

st.title("MCP Chat")
st.info("ask only about hyderbad bangalore chennai delhi pune weather")
if "history" not in st.session_state:
    st.session_state["history"] = []

query = st.text_input("Ask something")

if st.button("Send") and query:
    try:
        response = requests.post(
            f"{API}/chat",
            json={"query": query},
            timeout=120,
        )
        response.raise_for_status()
        data = response.json()
        st.session_state["history"].append(
            (query, data["answer"], data.get("tools_used", []))
        )
    except requests.RequestException as error:
        st.error(f"Backend error: {error}")

for user, bot, tools_used in st.session_state["history"]:
    st.markdown(f"**You:** {user}")
    st.markdown(f"**AI:** {bot}")
    if tools_used:
        st.caption("Tools used: " + ", ".join(tools_used))
