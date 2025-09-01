import streamlit as st
from groq import Groq

st.title("Research Assistant")

# Use API key from Streamlit secrets
api_key = st.secrets["GROQ_API_KEY"]

# Initialize Groq client
client = Groq(api_key=api_key)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state["messages"] = [
        {"role": "system", "content": "You are a research assistant."}
    ]

# Display previous chat (skip system prompt in UI)
for message in st.session_state["messages"]:
    if message["role"] != "system":
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# Handle new input
if prompt := st.chat_input("Ask me anything!"):
    st.session_state["messages"].append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        # Trim history (keep system + last 4 interactions)
        MAX_HISTORY = 4
        history = [st.session_state["messages"][0]] + st.session_state["messages"][-MAX_HISTORY:]

        # Stream response from Groq
        stream = client.chat.completions.create(
            model="llama-3.1-8b-instant",  # or "llama-3.1-70b-versatile"
            messages=history,
            temperature=0.2,
            max_tokens=800,
            stream=True
        )

        response_text = ""
        placeholder = st.empty()
        for chunk in stream:
            if hasattr(chunk.choices[0].delta, "content"):
                token = chunk.choices[0].delta.content
                if token:
                    response_text += token
                    placeholder.markdown(response_text)

    st.session_state["messages"].append({"role": "assistant", "content": response_text})
