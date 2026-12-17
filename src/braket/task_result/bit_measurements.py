# Copyright Amazon.com Inc. or its affiliates. All Rights Reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License"). You
# may not use this file except in compliance with the License. A copy of
# the License is located at
#
#     http://aws.amazon.com/apache2.0/
#
# or in the "license" file accompanying this file. This file is
# distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF
# ANY KIND, either express or implied. See the License for the specific
# language governing permissions and limitations under the License.

from pydantic.v1 import BaseConfig, ValidationError, conint, conlist
from pydantic.v1.fields import ModelField
from pydantic.v1.schema import field_schema

_BIT_ROWS_FIELD = ModelField.infer(
    name="measurements",
    value=None,
    annotation=conlist(conlist(conint(ge=0, le=1), min_items=1), min_items=1),
    class_validators=None,
    config=BaseConfig,
)
_BITS = {0, 1}


class BitMeasurements:
    """0/1 shot rows; plain int rows skip per-bit validation, anything else uses conint."""

    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def __modify_schema__(cls, schema: dict) -> None:
        schema.update(field_schema(_BIT_ROWS_FIELD, model_name_map={})[0])
        schema.pop("title", None)

    @classmethod
    def validate(cls, value: object) -> list[list[int]]:
        if (
            type(value) is list
            and value
            and all(
                type(row) is list and row and set(map(type, row)) == {int} and set(row) <= _BITS
                for row in value
            )
        ):
            return [list(row) for row in value]
        result, errors = _BIT_ROWS_FIELD.validate(value, {}, loc=())
        if errors:
            raise ValidationError([errors], cls)
        return result
