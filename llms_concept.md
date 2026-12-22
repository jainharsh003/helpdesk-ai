## LLM Concepts: Tokens, Context Window and Temperature

### 1. Tokens
Tokens are the small units of text that an LLM processes. A token can represent a complete word, part of a word, or punctuation. Models process input and generate output in tokens.

### 2. Context Window
The context window is the maximum amount of information, measured in tokens, that an LLM can process during a single interaction. It includes the input instructions, user prompt, conversation history and generated response.

### 3. Temperature
Temperature controls the randomness and variation in an LLM's generated responses.

- **Temperature 0:** Generally produces more consistent and predictable responses.
- **Temperature 1:** Allows more variation and potentially more creative responses.

### 4. Temperature Experiment: 0 vs 1

I tested the same prompt using two different temperature settings:

| Parameter | Temperature 0 | Temperature 1 |
|---|---|---|
| Response consistency | Generally higher | Generally lower |
| Response variation | Usually lower | Usually higher |
| Predictability | More predictable | Less predictable |

**Observation:** Temperature 0 generally produces more consistent answers, whereas temperature 1 allows greater variation in wording and responses. The actual difference depends on the model and the prompt.

*Note: The actual Gemini responses generated during testing should be recorded here to demonstrate the experiment.*

(.venv) PS C:\Users\Harsh Jain\helpdesk-ai> python -u .\llm_hello.py "Hello Gemini, How are you?" --temperature 0

Gemini Response:
Hello! I'm doing well, thank you for asking. How can I assist you with any IT or technical issues today?



(.venv) PS C:\Users\Harsh Jain\helpdesk-ai> python -u .\llm_hello.py "Hello Gemini, How are you?" --temperature 1

Gemini Response:
Hello! I'm doing well, thank you. How can I assist you with your IT questions or technical issues today?