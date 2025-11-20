import chainlit as cl
import dspy
import os

# from dspy.retrieve import ...  # Import any retrievers or modules as needed

# Set up DSPy with your preferred LM (e.g., OpenAI)
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")

lm = dspy.LM(
    model="openrouter/x-ai/grok-4-fast",  # grok-code-fast-1  anthropic/claude-sonnet-4-20250514  anthropic/claude-sonnet-4
    api_base="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
    cache=False,
    temperature=0.5
)

dspy.settings.configure(lm=lm)

# Define a conversational DSPy signature
class ConversationalQA(dspy.Signature):
    """Answer questions based on input and conversation history."""
    history: str = dspy.InputField(desc="Previous conversation history as a formatted string.")
    question: str = dspy.InputField()
    answer: str = dspy.OutputField()


# A simple DSPy program (you can optimize this later)
class QAModule(dspy.Module):
    def __init__(self):
        super().__init__()
        self.generate_answer = dspy.ChainOfThought(ConversationalQA)

    def forward(self, history, question):
        return self.generate_answer(history=history, question=question)


# Instantiate the DSPy program
qa_program = QAModule()


# Initialize session history on chat start
@cl.on_chat_start
async def start():
    cl.user_session.set("history", [])  # List of dicts: [{'role': 'user'/'assistant', 'content': str}]


# Chainlit chat handler
@cl.on_message
async def main(message: cl.Message):
    # Get current history
    history = cl.user_session.get("history")

    # Append the new user message to history
    history.append({"role": "user", "content": message.content})

    # Format history as a string for DSPy (e.g., "User: msg1\nAssistant: resp1\nUser: msg2\n...")
    formatted_history = "\n".join(
        [f"{msg['role'].capitalize()}: {msg['content']}" for msg in history]
    )

    # Use DSPy to process with history and question
    response = qa_program(history=formatted_history, question=message.content)

    # Append the assistant's response to history
    history.append({"role": "assistant", "content": response.answer})
    cl.user_session.set("history", history)

    # Send the response back via Chainlit
    await cl.Message(content=response.answer).send()