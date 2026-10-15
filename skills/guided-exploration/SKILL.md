---
name: guided-exploration
description: Guide a user through a change, PR review, system, or concept one step at a time. Use when they request a guided walkthrough with pauses, questions, and acknowledgment before continuing. Map the full exploration first, give every step a visual and concrete example, and offer an interactive HTML recap at the end. A plain request for a review or explanation does not itself require this workflow.
---

# Guided exploration

Build a shared map, then explore one step per acknowledgment. Keep the map stable so questions and detours do not lose the thread.

## Prepare the map

1. Identify the subject, the user's goal, and the relevant starting state. Ask about ambiguity that would materially change the exploration.
2. Inspect enough evidence to map the whole subject before teaching individual steps. For a change or PR, inspect the relevant source and diff. Identify the repository and revision. Use `gh` for GitHub access when available.
3. Present a numbered map covering the full agreed scope. Give each step a stable ID, a short title, and the question it answers. Choose boundaries based on the subject, without forcing a fixed number of steps.
4. Choose concrete examples. Prefer one evolving example when it connects the steps naturally. Use separate examples when the concepts need different contexts.
5. Keep the map in the conversation. Write an initial map artifact only when requested or useful for a long exploration. Do not require an artifact before starting.

The map is an outline, not the full lesson. After presenting it, explain only the first step, unless the user wants to discuss the map first. Preserve the user's requested order. Otherwise, choose an order that makes dependencies clear.

## Explain one step

For each step:

- Identify its ID, title, and position in the map.
- Explain the concrete behavior first. Then introduce the terms and mechanism needed to understand it.
- Include a visual that teaches this step. Use a diagram, annotated code sketch, rendered HTML, generated image, or another suitable visual. Text that merely says a visual exists does not satisfy this requirement.
- Walk through a concrete example with specific actors, inputs, transitions, and results as applicable. Connect it to the continuing example when one exists.
- Distinguish confirmed behavior, proposed behavior, and teaching simplifications. State material evidence gaps. Link source evidence for claims about real implementations.
- State the main takeaway, then invite questions or acknowledgment. For example: "What should we unpack here? Say 'next' when you want step S3."

Keep the step small enough for discussion. A broad step can have substeps, but each substep needs the same visual, example, and acknowledgment gate. Update the map visibly.

Use the simplest visual that explains the mechanism. Prefer Mermaid for a small static flow or inline SVG/HTML for state changes. Use image generation when an illustration helps. If the interface cannot render a visual, provide a readable text diagram or an accessible local visual artifact.

## Pause and handle questions

After the current step, end the turn and wait for the user. Do not continue in another tool call, background task, or timed wait.

- Advance only after an explicit acknowledgment or instruction to continue, such as "next," "got it," or "continue."
- Treat a question as a request to explain the current material, not as acknowledgment. Answer it and remain at the current step.
- If a reply includes both acknowledgment and a blocking question, answer the question before advancing. If the user explicitly requests both an answer and advancement, do both.
- Explain a side question at the depth needed to answer it. Add a visual or example when it helps resolve the confusion.
- If a question belongs to a later step, answer what is needed now and link it to that step. Do not automatically deliver the intervening steps.
- Allow jumps, revisits, and map changes when the user asks. A jump authorizes the requested destination, not every remaining step.
- If new evidence changes an earlier explanation, correct it and update the affected example and map entries.

After a detour, state the current location and the next planned step in one sentence. Do not repeat the whole map after every answer.

## Keep continuity

Maintain a compact record in the conversation or an existing session artifact:

- The subject, scope, source revision, and map with stable IDs.
- The current step and whether it awaits acknowledgment.
- Completed, pending, and skipped steps.
- Example state as it changes across steps.
- Questions and answers linked to their originating steps, including corrections and unresolved questions.

Do not present an acknowledgment that never occurred. After a context interruption, recover the latest record and user messages before continuing. If the acknowledgment state is uncertain, ask instead of advancing.

Preserve IDs when adding or reordering steps. Explain a material map change before teaching the changed path.

## Finish and offer the recap

After the last step, wait for acknowledgment and handle remaining questions. Then summarize the exploration briefly and name unresolved points.

Ask whether the user wants an HTML artifact capturing the exploration and questions. Make this offer even when an initial map artifact exists. If they already requested the final artifact, create it without asking again.

When accepted, read [references/html-recap.md](references/html-recap.md). Build the recap from the actual session, including corrections. Do not invent discussion or mark skipped steps as explored.

This skill controls teaching and pacing. Apply relevant review or domain guidance when needed for accuracy. A walkthrough does not authorize code changes, PR comments, or publishing.
