from pydantic import BaseModel


class PostQueryInput(BaseModel):
    text: str


class PostQueryOutput(BaseModel):
    input: str
    output: str
    intermediate_steps: list
