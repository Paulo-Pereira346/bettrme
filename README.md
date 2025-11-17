# 🤖 BettrMe.AI Customer Support Chatbot

This project is a resilient customer support chatbot designed for **BettrMe.AI**. It uses the **Google Gemini API** and **Streamlit** to handle difficult conversations gracefully. The bot is engineered to detect aggressive, rude, or off-topic user inputs and automatically de-escalate tension or redirect the conversation back to helpful topics.

## 🧠 Design & Approach

It consits of two parts that require just a single API call:
1.  **Silent Classification:** The model internally categorizes the input as `[NORMAL]`, `[AGGRESSIVE]`, `[RUDE]`, or `[OFF_TOPIC]`.
2.  **Conditional Response:** Based on that internal classification, the model strictly follows specific behavioral rules (e.g., ignoring insults, pivoting off-topic queries) to generate the final response.

This approach creates a bot that is both context-aware and highly efficient, capable of running smoothly even on strict API rate limits.

## 🚀 How to Run Locally

### 1. Prerequisites
You need Python installed on your system and a **Google Gemini API Key** (available from Google AI Studio).

### 2. Installation
Clone this repository or download the files. Open your terminal/command prompt in the project folder and run:

```bash
pip install -r requirements.txt