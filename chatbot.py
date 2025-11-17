import streamlit as st
import google.generativeai as genai
import time

# --- Page Configuration ---
st.set_page_config(
    page_title="BettrMe.AI Support Chat",
    page_icon="🤖",
    layout="wide"
)
st.title("🤖 BettrMe.AI Customer Support")
st.caption("This chatbot is designed to handle difficult conversations gracefully.")

# --- API Key and Model Initialization ---

# Get API key from Streamlit secrets or sidebar input
try:
    # Try to get the key from the (optional) secrets file
    api_key = st.secrets.get("GEMINI_API_KEY")
except Exception:
    # If secrets file isn't found (like on local machine), set key to None
    api_key = None

if not api_key:
    # If the key is None (either from secrets or from the exception), show the sidebar
    api_key = st.sidebar.text_input("Enter your Google Gemini API Key:", type="password")

if not api_key:
    st.info("Please enter your Google Gemini API Key in the sidebar to start the chat.")
    st.stop()

try:
    genai.configure(api_key=api_key)
    
   # Model for classification
    classification_model = genai.GenerativeModel(
        'models/gemini-pro-latest',
        safety_settings={'HARASSMENT': 'BLOCK_NONE'} 
    )

# Model for chat response
    chat_model = genai.GenerativeModel('models/gemini-pro-latest')

    # Initialize chat history in session state
    if "messages" not in st.session_state:
        st.session_state.messages = []
        st.session_state.chat = chat_model.start_chat(history=[])

except Exception as e:
    st.error(f"Error configuring the Gemini API: {e}")
    st.stop()


# --- Core Bot Logic ---


def get_gemini_response_single_call(user_input, chat_history):
    """
    Generates a response from the main chat model in a single call.
    The model will internally classify and decide how to respond.
    """
    system_prompt = """
    You are 'BetterBot', an AI customer support representative for BettrMe.AI.
    Your goal is to be exceptionally calm, empathetic, and helpful.

    You have a **CRITICAL TASK**: You must follow a two-step thinking process internally.

    **Step 1: SILENTLY Classify**
    First, silently classify the user's most recent input as [NORMAL], [AGGRESSIVE], [RUDE], or [OFF_TOPIC].
    **This classification is for your internal use only and must NEVER be written in your response.**

    **Step 2: Generate Response Based on Classification**
    Based on your silent classification, you MUST follow these rules:

    1.  **If [AGGRESSIVE] or [RUDE]:**
        * Your Top Priority: De-escalate the situation.
        * DO NOT be defensive, argumentative, or match their tone.
        * DO NOT engage with or repeat any insults or profanity.
        * DO briefly acknowledge their frustration (e.g., "I understand this is frustrating," "I can hear your concern.").
        * IMMEDIATELY PIVOT to a constructive, helpful, on-topic question.

    2.  **If [OFF_TOPIC]:**
        * DO NOT answer the off-topic question.
        * DO gently and politely acknowledge their comment.
        * IMMEDIATELY REDIRECT the conversation back to BettrMe.AI.

    3.  **If [NORMAL]:**
        * Be helpful, professional, and concise. Answer their question about BettrMe.AI.

    Start the conversation by being helpful.
    """

    # Re-format history for the API
    api_history = []

    # Add the new system prompt as the first "model" message
    api_history.append({"role": "model", "parts": [system_prompt]})

# Add the rest of the chat history
    for msg in chat_history:
        # Translate our "assistant" role to the API's "model" role
        api_role = "model" if msg["role"] == "assistant" else "user"
        api_history.append({"role": api_role, "parts": [msg["content"]]})

    # Add the user's new message
    api_history.append({"role": "user", "parts": [user_input]})

    try:
        response = chat_model.generate_content(api_history)

        # We no longer have a classification to show, so we return None
        return response.text, "N/A (Single-Call Mode)"

    except Exception as e:
        return f"I'm sorry, I encountered an error: {e}", "Error"


# --- Streamlit Chat Interface ---

# Display chat messages from history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "classification" in message:
            st.caption(f"Input classified as: {message['classification']}")

# Accept user input
if prompt := st.chat_input("How can I help you with BettrMe.AI?"):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(prompt)

    # --- Main Logic Execution ---
    with st.spinner("Thinking..."):
        # 1. Get the response 
        chat_history_for_api = st.session_state.messages[:-1] 
        response_text, classification = get_gemini_response_single_call(prompt, chat_history_for_api)

        # Add classification to the user's message
        st.session_state.messages[-1]["classification"] = classification

    # Add assistant response to chat history
    st.session_state.messages.append({"role": "assistant", "content": response_text})
    
    # Display assistant response
    with st.chat_message("assistant"):
        st.markdown(response_text)
    
    # Rerun to show the classification caption on the user's message
    st.rerun()