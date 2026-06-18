from openai import OpenAI
import os
import gradio as gr
from dotenv import load_dotenv

# ── Load Environment Variables ───────────────────────────────
# Reads the API key from the .env file so we don't hardcode secrets
load_dotenv()

# ── API Client Setup ─────────────────────────────────────────
# Using OpenAI SDK pointed at NVIDIA's endpoint (they use the same format)
client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=os.getenv("NVIDIA_GPT_API_KEY")
)

# ── Personality System Prompts ───────────────────────────────
# Each personality defines how the AI should behave and respond.
# The key is the display name, the value is the system prompt.
question_types = {
    "MCQs": "Generate multiple-choice questions from the given content.",
    "Short Answer": "Generate short-answer questions from the given content.",
    "Interview": "Generate interview-style questions from the given content."
}

# ── Core Function ────────────────────────────────────────────
# Takes the user's question and chosen personality,
# sends it to the AI model, and returns the response.
def question_generator(content, persona):
    response = client.responses.create(
        model="openai/gpt-oss-120b",
        instructions=question_types[persona],  # System prompt for personality
        input=content,                       # The user's question
        temperature=0.7,                      # Balance between creative and precise
        max_output_tokens=500                # Limit response length
    )
    return response.output_text

# ── Gradio Web Interface ────────────────────────────────────
# Builds the entire web UI from our function — no HTML needed.
demo = gr.Interface(
    fn=question_generator,
    inputs=[
        gr.Textbox(
            lines=6,
            placeholder="Paste study material or content here...",
            label="Input Content"
        ),
        gr.Radio(
            choices=list(question_types.keys()),
            value="MCQs",
            label="Question Type"
        )
    ],
    outputs=gr.Textbox(lines=12, label="Generated Questions"),
    title="Question Generator",
    description="Generate MCQs, short-answer, or interview-style questions from given content using Gemini."
)

# ── Launch the App ───────────────────────────────────────────
if __name__ == "__main__":
    demo.launch(debug=True)