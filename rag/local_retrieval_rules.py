"""Read source-specific match rules from local data, alongside the citation registry."""

from pathlib import Path
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, ValidationError

_RULES_PATH = Path("data/processed/local-retrieval-rules.json")
_Anchor = Annotated[str, Field(min_length=1)]


class MobilityPassageRules(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    anchors: list[_Anchor]
    answer: _Anchor


class _LocalRules(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    planta: dict[str, list[_Anchor]] = Field(default_factory=dict)
    cosecha: dict[str, _Anchor] = Field(default_factory=dict)
    salud_clasico: dict[str, list[_Anchor]] = Field(default_factory=dict)
    mobility: dict[str, MobilityPassageRules] = Field(default_factory=dict)


def load_local_rules() -> _LocalRules:
    """Leave the affected selectors without source rules when data is absent or invalid."""
    try:
        return _LocalRules.model_validate_json(_RULES_PATH.read_bytes())
    except (OSError, ValidationError):
        return _LocalRules()
