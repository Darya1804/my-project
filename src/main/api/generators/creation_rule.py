from dataclasses  import dataclass
@dataclass
class CreationRule:
    regex: str


@dataclass
class PasswordCreationRule(CreationRule):
    def __init__(self):
        super().__init__(regex=r'^[A-Z]{3}[a-z]{1}[0-9]{2}[!$_]{4}$')