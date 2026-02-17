# Continuous Learning AI Assistant Design

## Overview
A domain-specific conversational AI assistant for an educational SaaS platform that improves over time by learning from user interactions. This project uses **LangGraph** to orchestrate the learning loop.

## Core Concepts

### 1. Continuous Learning Definition
In this architecture, continuous learning is implemented as **Memory-Augmented Generation**. The model weights remain static, but the *context* provided to the model evolves.
-   **Short-term**: Session memory (standard chat history).
-   **Long-term**: User profile and preference store (persisted state).

### 2. Learning Signals
The system listens for specific signals to trigger updates:
-   **Explicit Feedback**: "I like this", "This is too complex".
-   **Implicit Constraints**: User specifying a format "Give me a python list" -> Inference: User likely uses Python.
-   **Corrections**: "Actually, the API endpoint is `/v2/users`" -> System notes valid knowledge correction (scoped to user/session for safety).

### 3. Safeguards & Controls
To prevent "poisoning" the assistant with bad data:
-   **Scoping**: Learned information is primarily scoped to the *individual user*.
-   **Confirmation**: Ambiguous feedback does not trigger an update.
-   **Conflict Resolution**: New explicit instructions override old inferred preferences.

## Architecture (LangGraph)

### Graph Flow
1.  **Input**: User message.
2.  **Load Context**: Retrieve persistent user profile.
3.  **Generate**: LLM produces a response conditioned on the profile.
4.  **Analyze (Parallel)**: A "Reflective" agent analyzes the interaction for potential learning signals.
5.  **Update**: If a signal is found, update the persistent profile.

### Components
-   **`State`**: Holds the conversation history and the active user profile.
-   **`Store`**: A JSON-file based persistence layer (mocking a DB).
-   **`Learner`**: A specialized LLM call that extracts structured preference updates from natural language.

## Evaluation
We measure success by:
1.  **Profile Accuracy**: Does the system correctly extract "Beginner" from "I'm new to this"?
2.  **Response Adaptation**: Does the second response reflect the learned preference?
3.  **Drift Check**: Does the system avoid hallucinating preferences that weren't stated?

## How to Run

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Set up Environment**:
    - Copy `.env.example` to `.env`
    - Add your Google API Key: `GOOGLE_API_KEY=AIza...`
      (Get one from [Google AI Studio](https://aistudio.google.com/))

3.  **Run Verification Script**:
    This script demonstrates the learning loop:
    ```bash
    python verify_learning.py
    ```

4.  **Run Tests**:
    ```bash
    python test_mock.py
    ```
