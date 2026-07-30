
from pydantic import BaseModel, Field


class DocumentSection(BaseModel):
    Title: str
    Content: str
    Order: int

class ReviewDraft(BaseModel):
    Title: str = "Automated Literature Review"
    Sections: list[DocumentSection] = Field(default_factory=list)
    
    def assemble(self) -> str:
        self.Sections.sort(key=lambda x: x.Order)
        return "\n\n".join(f"# {sec.Title}\n\n{sec.Content}" for sec in self.Sections)
