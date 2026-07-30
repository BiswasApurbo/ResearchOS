class VersionManager:
    def __init__(self, parser_version: int):
        self.parser_version = parser_version
        
    def get_version_prefix(self) -> str:
        return f"v{self.parser_version}"
