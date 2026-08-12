# Импорт библиотеки rstr для генерации случайных строк, соответствующих регулярному выражению
import rstr
# Импорт модуля uuid для генерации универсальных уникальных идентификаторов (UUID)
import uuid
# Импорт модуля random для генерации случайных чисел и выбора случайных элементов
import random
# Импорт класса CreationRule из модуля src.main.api.generators.creation_rule,
# который используется как метаданные для задания правила генерации через регулярное выражение
from src.main.api.generators.creation_rule import CreationRule
# Импорт типов из модуля typing: Any (любой тип), get_type_hints (получение аннотаций типов),
# get_origin (получение исходного типа для обобщённых типов), Annotated (для аннотаций с метаданными),
# get_args (получение аргументов типов)
from typing import Any, get_type_hints, get_origin, Annotated, get_args


class RandomModelGenerator:
    """
    Класс, предоставляющий статические методы для генерации экземпляров произвольных моделей (классов)
    со случайными значениями полей, учитывая возможные правила генерации через аннотации Annotated[Тип, CreationRule].
    """

    @staticmethod
    def generate(cls: type) -> Any:
        """
        Генерирует экземпляр переданного класса cls, заполняя его поля случайными значениями
        в соответствии с их типами или правилами CreationRule, если они указаны.
        Возвращает объект типа cls (или Any, так как класс неизвестен статически).
        """
        # Получаем словарь аннотаций типов для класса cls, включая дополнительные метаданные (extras),
        # чтобы извлечь Annotated и CreationRule
        type_hints = get_type_hints(cls, include_extras=True)
        # Словарь для хранения значений полей, которые будут переданы в конструктор класса
        init_data = {}

        # Перебираем все поля (имена и их аннотированные типы) из полученных подсказок типов
        for field_name, annotated_type in type_hints.items():
            # Переменная для хранения правила генерации (объект CreationRule), если оно есть
            rule = None
            # Инициализируем переменную actual_type, вызывая annotated_type как функцию (это неверно!
            # annotated_type - это объект типа, например, str, int, или Annotated. Вызов annotated_type()
            # создаст экземпляр, что неправильно. Скорее всего, здесь ошибка, но мы комментируем как есть.
            # По задумке, actual_type должен быть типом поля, а не экземпляром.
            # В коде это фактически приводит к ошибке, но мы описываем, что здесь пытаются получить тип.
            actual_type = annotated_type()

            # Проверяем, является ли annotated_type обобщённым типом Annotated (например, Annotated[int, ...])
            if get_origin(annotated_type) is Annotated:
                # Если да, то извлекаем аргументы: первый - фактический тип, остальные - аннотации (метаданные)
                actual_type, *annotations = get_args(annotated_type)
                # Перебираем все дополнительные аннотации (метаданные)
                for ann in annotations:
                    # Если аннотация является экземпляром класса CreationRule, сохраняем её как правило
                    if isinstance(ann, CreationRule):
                        rule = ann
            # Если правило было найдено (rule не None), генерируем значение по регулярному выражению из правила
            if rule:
                # Вызываем вспомогательный метод для генерации по регулярному выражению,
                # передаём regex и фактический тип поля
                value = RandomModelGenerator._generate_from_regex(rule.regex, actual_type)
            else:
                # Если правила нет, генерируем значение на основе типа поля с помощью _generate_value
                value = RandomModelGenerator._generate_value(actual_type)
            # Сохраняем сгенерированное значение в словарь init_data под именем поля
            init_data[field_name] = value
        # Создаём и возвращаем экземпляр класса cls, передавая в конструктор все собранные значения полей
        return cls(**init_data)

    @staticmethod
    def _generate_from_regex(regex: str, field_type: type) -> Any:
        """
        Генерирует случайную строку, соответствующую переданному регулярному выражению regex,
        затем преобразует её в требуемый тип field_type (int, float или оставляет строкой).
        Возвращает значение нужного типа.
        """
        # Генерируем строку, удовлетворяющую регулярному выражению, с помощью rstr.xeger
        generated = rstr.xeger(regex)
        # Если целевой тип - int, преобразуем строку в целое число
        if field_type is int:
            return int(generated)
        # Если целевой тип - float, преобразуем строку в число с плавающей точкой
        if field_type is float:
            return float(generated)
        # Иначе возвращаем строку как есть (для str или других типов, которые не требуют преобразования)
        return generated

    @staticmethod
    def _generate_value(field_type: type) -> Any:
        """
        Генерирует случайное значение для поля заданного типа field_type.
        Поддерживаются типы: str, int, float, bool, list, а также вложенные классы (рекурсивный вызов generate).
        Если тип не распознан, возвращает None.
        """
        # Если тип поля - строка, генерируем UUID, берём первые 8 символов и возвращаем как строку
        if field_type is str:
            return str(uuid.uuid4())[:8]
        # Если тип - целое число, генерируем случайное целое от 1 до 9999 включительно
        elif field_type is int:
            return random.randint(1, 9999)
        # Если тип - число с плавающей точкой, генерируем случайное вещественное от 0 до 100 с округлением до 2 знаков
        elif field_type is float:
            return round(random.uniform(0, 100.), 2)
        # Если тип - булев, возвращаем случайное значение True или False
        elif field_type is bool:
            return random.choice([True, False])
        # Если тип - список, возвращаем список с одним элементом - строкой из 5 символов UUID
        elif field_type is list:
            return [str(uuid.uuid4())[:5]]
        # Если field_type является классом (типом, а не экземпляром) и не совпал ни с одним из вышеперечисленных,
        # предполагаем, что это вложенная модель, и рекурсивно вызываем generate для этого типа
        elif isinstance(field_type, type):
            return RandomModelGenerator.generate(field_type)
        # Если ни одно условие не подошло, возвращаем None (например, для неподдерживаемых типов)
        return None