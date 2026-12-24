# AI Research Agent

A single CrewAI agent that searches the web with DuckDuckGo and writes a report.
Built with Streamlit and Groq (`openai/gpt-oss-120b`).

## Deploy on Streamlit Community Cloud
1. Get a free API key at https://console.groq.com/keys
2. Upload these files to a GitHub repository.
3. On https://share.streamlit.io choose **Create app**, pick the repository, set the main file to `app.py`.
4. In **Advanced settings**, choose Python **3.12** and add the secret:
   `GROQ_API_KEY = "gsk_your_key_here"`
5. Click **Deploy**.
