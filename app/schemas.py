from pydantic import BaseModel, Field


class Segment(BaseModel):
    text: str
    start: float | None = None  # seconds; None for pasted text without timestamps
    end: float | None = None


class Chunk(BaseModel):
    video_id: str
    index: int
    text: str
    start: float | None = None
    end: float | None = None


class Hit(BaseModel):
    chunk: Chunk
    score: float


class Turn(BaseModel):
    question: str = Field(max_length=500)
    answer: str = Field(max_length=5000)


class Citation(BaseModel):
    n: int
    video_id: str
    start: float | None
    end: float | None
    quote: str


class Answer(BaseModel):
    text: str
    citations: list[Citation] = []
    covered: bool = True
    overview: bool = False  # question is about the whole lecture
    model: str = ""
    tokens: int = 0
