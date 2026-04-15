"""W2P-Agent configuration."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Config:
    n_slides: int = 8
    language: str = "Chinese"
    tone: str = "professional"
    verbosity: str = "standard"
    output_dir: str = "./output"
    enable_themed_image: bool = True
    ollama_url: str = "http://localhost:11434"
    ollama_image_model: str = "x/z-image-turbo:latest"
    custom_instructions: Optional[str] = None

    @classmethod
    def from_dict(cls, d: dict) -> "Config":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})
