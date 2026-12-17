class MetadataFilter:
    @staticmethod
    def apply(results, filters):
        if not filters:
            return results
        filtered = []
        for result in results:
            metadata = result.get("metadata", {}) if isinstance(result, dict) else getattr(result, "metadata", {})
            if all(metadata.get(key) == value for key, value in filters.items()):
                filtered.append(result)
        return filtered