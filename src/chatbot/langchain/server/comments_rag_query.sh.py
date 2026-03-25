from pydantic import BaseModel


class CommentsQueryInput(BaseModel):
    postId: str
    content: str


class CommentsQueryOutput(BaseModel):
    input: str
    output: str
    intermediate_steps: list[str]
