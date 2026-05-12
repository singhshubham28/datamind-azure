import streamlit as st

token = st.query_params.get("token", "")

if token:
    # Token present — redirect to Streamlit backend with token
    st.markdown(
        f'<meta http-equiv="refresh" content="0; url=http://localhost:8501/?token={token}">',
        unsafe_allow_html=True
    )
else:
    # No token — redirect back to Flask login page
    st.markdown(
        '<meta http-equiv="refresh" content="0; url=http://127.0.0.1:5000/?modal=signin">',
        unsafe_allow_html=True
    )

st.stop()