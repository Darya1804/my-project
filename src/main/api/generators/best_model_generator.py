import rstr
import uuid
import random
from src.main.api.generators.creation_rule import CreationRule
from typing import  Any, get_type_hints, get_origin, Annotated, get_args


#
#
# class CreateUserRequest(BaseModel):
#     username: Annotated[str, CreationRule(regex=r'^[A-Za-z0-9]{3,15}$')]
#     password: Annotated[str, CreationRule(regex=r'^[A-Z]{3}[a-z]{1}[0-9]{2}[!$_]{4}$')]
#     role: Annotated[str, CreationRule(regex=r'^ROLE_USER')]
# #
class RandomModelGenerator:
    @staticmethod
    def generate(cls: type) -> Any:
        type_hints = get_type_hints(cls, include_extras=True)

        init_data = {}

        for field_name, annotated_type in type_hints.items():

            if RandomModelGenerator._check_annotation(annotated_type):
                value = RandomModelGenerator._generate_for_annotated(annotated_type, annotated_type)
            else:
                value = RandomModelGenerator._generate_value(annotated_type)

            init_data[field_name] = value

        return cls(**init_data)

    @staticmethod
    def _check_annotation(annotated_type: type) -> bool:
        return get_origin(annotated_type) is Annotated

    @staticmethod
    def _generate_for_annotated(annotation: Any, annotated_type: type) -> Any:
        actual_type, *annotations = get_args(annotated_type)

        for ann in annotations:
            if isinstance(ann, CreationRule):
                rule = ann

                value = RandomModelGenerator._generate_from_regex(rule.regex, actual_type)
                return value
        return  None



    @staticmethod
    def _generate_from_regex(regex: str, field_type: type) -> Any:
        generated = rstr.xeger(regex)
        if field_type is int:
            return int(generated)
        if field_type is float:
            return float(generated)
        return generated

    @staticmethod
    def _generate_value(field_type: type) -> Any:
        if field_type is str:
            return str(uuid.uuid4())[:8]
        elif field_type is int:
            return random.randint(1, 9999)
        elif field_type is float:
            return round(random.uniform(0, 100.), 2)
        elif field_type is bool:
            return random.choice([True, False])
        elif field_type is list:
            return [str(uuid.uuid4())[:5]]
        elif isinstance(field_type, type):
            return RandomModelGenerator.generate(field_type)
        return None




