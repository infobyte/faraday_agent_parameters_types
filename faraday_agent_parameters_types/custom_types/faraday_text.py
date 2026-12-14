from ..faraday_agent_parameters_types import TypeSchema
from marshmallow import fields, ValidationError, validates
from dataclasses import dataclass, field

MAX_TEXT_LENGTH = 8192


@dataclass
class FaradayText:
    data: str = str()
    class_name: str = field(default="text", init=False)
    # The front uses `base` to decide how to draw the field, so it still looks like a string input
    base: str = field(default="string", init=False)


class FaradayTextSchema(TypeSchema):
    data = fields.String()
    type = FaradayText

    @validates("data")
    def validate_length_characters(self, text):
        if len(text) > MAX_TEXT_LENGTH:
            raise ValidationError(f"Max length {MAX_TEXT_LENGTH}. Your text {len(text)}")
