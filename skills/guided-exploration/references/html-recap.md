# Interactive HTML recap

Read this reference when the user accepts or has already requested the final recap.

## Content

Create a standalone HTML document covering the agreed subject and actual discussion. Keep the main exploration readable from beginning to end.

- State the scope and source revision. Include relevant source links and material verification limits.
- Use the session's stable step IDs in navigation and section anchors.
- Include each explored step's explanation, visual, concrete example, and takeaway.
- Preserve the evolving example's inputs and state across steps. Keep separate examples distinct when the session used several.
- Put side questions and answers under their originating steps in collapsed `<details>` elements. Use the question as the `<summary>`.
- Put corrections into the main explanation. Preserve a side discussion only when it adds useful reasoning. Do not repeat a corrected claim as fact.
- Identify unresolved questions and skipped or unvisited steps. Distinguish new synthesis from material discussed during the session.

## Interaction and presentation

Include navigation between steps and at least one interaction that helps explain the subject. Suitable choices include a state slider, input controls, an event stepper, or a before/after toggle. Collapsible questions alone do not satisfy the explanatory interaction requirement.

Use the actual example to drive the interaction. Clearly label a simulation or teaching model and explain where it differs from the real system. Do not imply that a browser simulation verifies implementation behavior.

Make visuals available when the document opens. Prefer inline SVG and embedded assets for portability. If using Mermaid.js, render it ahead of time or provide a rendered SVG or image fallback. Do not use ASCII art or text diagrams as a fallback. Avoid a runtime dependency on a remote renderer.

Use semantic headings, keyboard-operable controls, visible focus, readable contrast, and a responsive layout. Keep the main explanation readable if JavaScript is unavailable. Provide useful text for diagrams and print styles that reveal the side questions.

## Verify and deliver

Save to the user's requested destination or the workspace's deliverables directory. Link the HTML in the final response. Open it in the available preview when useful.

Check the rendered document when a browser or preview tool is available. Exercise navigation, collapsible questions, and explanatory controls. Check narrow layouts and ensure that visuals appear. Fix observed defects before delivery.

If rendering tools are unavailable, inspect the HTML and its local dependencies. State that interactive and visual behavior remains unverified. Do not report source inspection as a successful browser test.
