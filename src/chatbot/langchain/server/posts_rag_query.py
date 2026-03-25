from pydantic import BaseModel


class PostsQueryInput(BaseModel):
    userId: str
    content: str
    likes: list[str]
    dislikes: list[str]


class PostsQueryOutput(BaseModel):
    input: str
    output: str
    intermediate_steps: list[str]
