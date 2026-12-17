class SourceCitation:
    @staticmethod
    def format(results):
        sources = []
        seen = set()
        for result in results:
            metadata = result.get("metadata", {}) if isinstance(result, dict) else {}
            source = metadata.get("source") or metadata.get("source_path") or "Unknown source"
            if source not in seen:
                seen.add(source)
                sources.append(source)
        return sources

    @staticmethod
    def append(answer, results):
        sources = SourceCitation.format(results)
        if not sources:
            return answer
        return f"{answer}\n\nSources: " + ", ".join(sources)