import chainlit as cl
import dspy
import os
# from dspy.retrieve import

# Import any retrievers or modules as needed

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

# Define a simple DSPy signature and program
class BasicQA(dspy.Signature):
    """Answer questions based on input."""
    question: str = dspy.InputField()
    answer: str = dspy.OutputField()


# A simple DSPy program (you can optimize this later)
class QAModule(dspy.Module):
    def __init__(self):
        super().__init__()
        self.generate_answer = dspy.ChainOfThought(BasicQA)

    def forward(self, question):
        return self.generate_answer(question=question)


# Instantiate the DSPy program
qa_program = QAModule()


# Chainlit chat handler
@cl.on_message
async def main(message: cl.Message):
    # Use DSPy to process the user's message
    response = qa_program(question=message.content)

    # Send the response back via Chainlit
    await cl.Message(content=response.answer).send()

# Run with: chainlit run app.py