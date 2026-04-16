class DedupeService:
    def is_duplicate_url(self, url: str, seen_urls: set[str]) -> bool:
        return url in seen_urls
