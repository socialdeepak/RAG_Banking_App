from rag.prompt_templates import SYSTEM_PROMPT, build_rag_prompt
from rag.response_generator import ResponseGenerator
from rag.source_citation import SourceCitation


class RAGChain:
    def __init__(self, retriever, response_generator=None):
        self.retriever = retriever
        self.response_generator = response_generator or ResponseGenerator()

    def ask(self, question, k=4, filters=None, extra_context=None, history=None):
        if not isinstance(question, str) or not question.strip():
            raise ValueError("question must be a non-empty string")

        results = self.retriever.retrieve(question, k=k, filters=filters)
        evidence = []
        if extra_context and extra_context.get("text"):
            evidence.append({
                "text": extra_context["text"],
                "metadata": {"source": extra_context.get("source", "Selected demo case")},
                "score": 1.0,
                "index": -1,
            })
        evidence.extend(results)
        if not evidence:
            return {
                "answer": "I couldn't find supporting material in the selected library scope. Try broader wording or select All products.",
                "sources": [], "results": [],
            }

        context_parts = [
            f"[{index + 1}] {result['text']}"
            for index, result in enumerate(evidence)
        ]
        prior_turns = []
        for item in (history or [])[-6:]:
            role = "RM" if item.get("role") == "user" else "Assistant"
            content = str(item.get("content", "")).strip()
            if content:
                prior_turns.append(f"{role}: {content[:1200]}")

        prompt = build_rag_prompt(
            question=question,
            context="\n\n".join(context_parts),
            history="\n".join(prior_turns) or "No earlier conversation.",
        )
        answer = self.response_generator.generate(prompt, system_prompt=SYSTEM_PROMPT)
        return {
            "answer": answer,
            "sources": SourceCitation.format(evidence),
            "results": evidence,
        }
