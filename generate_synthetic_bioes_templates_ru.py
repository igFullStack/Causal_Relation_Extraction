import random
import re
from typing import List, Dict, Tuple

class MedicalCausalDataGenerator:
    def __init__(self):
        self.causes = [
            "генетическая мутация", "вирусная инфекция", "бактериальное заражение",
            "хронический стресс", "нарушение диеты", "гормональный дисбаланс",
            "воздействие токсинов", "аутоиммунный процесс", "дефицит витаминов",
            "травма головы", "воспалительный процесс", "нарушение кровообращения",
            "ожирение", "курение", "алкогольная интоксикация"
        ]
        
        self.effects = [
            "повышение артериального давления", "снижение иммунитета", "нарушение сна",
            "развитие диабета", "появление аллергии", "воспаление суставов",
            "нарушение пищеварения", "головокружение", "повышение температуры",
            "снижение когнитивных функций", "ухудшение зрения", "боли в груди"
        ]
        
        self.causal_verbs = ["вызывает", "приводит к", "провоцирует", "является причиной", "обусловливает"]
        self.effect_phrases = ["в результате", "как следствие", "что приводит к"]
        
        self.neutral_actions = [
            "пациент проходит обследование", "врач назначает терапию",
            "проводится лабораторный анализ", "рекомендуется наблюдение",
            "состояние стабилизировалось", "показатели в норме"
        ]

    def tokenize_with_punctuation(self, text: str) -> List[str]:
        """Токенизация с сохранением пунктуации"""
        return re.findall(r'\w+|[^\w\s]', text)

    def find_span_positions(self, tokens: List[str], span_text: str) -> List[int]:
        """Находит точные позиции спана в списке токенов"""
        span_tokens = self.tokenize_with_punctuation(span_text.lower())
        positions = []
        
        for i in range(len(tokens) - len(span_tokens) + 1):
            # Сравниваем токены, игнорируя регистр
            if [t.lower() for t in tokens[i:i+len(span_tokens)]] == span_tokens:
                positions = list(range(i, i + len(span_tokens)))
                break
        return positions

    def generate_direct_causal(self):
        cause = random.choice(self.causes)
        effect = random.choice(self.effects)
        
        templates = [
            f"{cause.capitalize()} {random.choice(self.causal_verbs)} {effect}.",
            f"Медицинские исследования показывают, что {cause} {random.choice(self.causal_verbs)} {effect}.",
            f"Установлено, что {cause} часто {random.choice(self.causal_verbs)} {effect} у пациентов."
        ]
        
        sentence = random.choice(templates)
        tokens = self.tokenize_with_punctuation(sentence)
        bioes_tags = self._mark_causal_pair(tokens, cause, effect)
        return sentence, tokens, bioes_tags, "direct"

    def generate_reverse_causal(self):
        cause = random.choice(self.causes)
        effect = random.choice(self.effects)
        
        templates = [
            f"{effect.capitalize()} часто возникает вследствие {cause}.",
            f"Развитие {effect} может быть связано с {cause}.",
            f"В клинической практике {effect} обычно является результатом {cause}."
        ]
        
        sentence = random.choice(templates)
        tokens = self.tokenize_with_punctuation(sentence)
        bioes_tags = self._mark_causal_pair(tokens, cause, effect)
        return sentence, tokens, bioes_tags, "reverse"

    def generate_implicit_causal(self):
        cause = random.choice(self.causes)
        effect = random.choice(self.effects)
        
        templates = [
            f"При наличии {cause} у пациентов наблюдается {effect}.",
            f"На фоне {cause} развивается {effect}.",
            f"{effect} — частое осложнение при {cause}."
        ]
        
        sentence = random.choice(templates)
        tokens = self.tokenize_with_punctuation(sentence)
        bioes_tags = self._mark_causal_pair(tokens, cause, effect)
        return sentence, tokens, bioes_tags, "implicit"

    def generate_negative_example(self):
        safe_actions = [
            "пациент проходит обследование", "врач назначает терапию",
            "проводится лабораторный анализ", "рекомендуется наблюдение"
        ]
        
        templates = [
            f"{random.choice(safe_actions).capitalize()}.",
            f"В медицинской карте отмечено, что {random.choice(safe_actions)}.",
            f"По данным обследования, {random.choice(safe_actions)}."
        ]
        
        sentence = random.choice(templates)
        tokens = self.tokenize_with_punctuation(sentence)
        bioes_tags = ['O'] * len(tokens)
        return sentence, tokens, bioes_tags, "negative"

    def _mark_causal_pair(self, tokens: List[str], cause: str, effect: str):
        """Разметка BIOES с правильной обработкой многословных сущностей"""
        bioes_tags = ['O'] * len(tokens)
        
        # Находим позиции причины
        cause_positions = self.find_span_positions(tokens, cause)
        if cause_positions:
            self._apply_bioes_tags(bioes_tags, cause_positions, 'CAUSE')
        
        # Находим позиции следствия
        effect_positions = self.find_span_positions(tokens, effect)
        if effect_positions:
            self._apply_bioes_tags(bioes_tags, effect_positions, 'EFFECT')
        
        return bioes_tags

    def _apply_bioes_tags(self, bioes_tags: List[str], positions: List[int], label: str):
        """Применяет BIOES теги к указанным позициям"""
        if not positions:
            return
            
        if len(positions) == 1:
            bioes_tags[positions[0]] = f'S-{label}'
        else:
            bioes_tags[positions[0]] = f'B-{label}'
            for i in positions[1:-1]:
                bioes_tags[i] = f'I-{label}'
            bioes_tags[positions[-1]] = f'E-{label}'

    def validate_example(self, example: Dict) -> bool:
        """Проверяет корректность разметки примера"""
        tokens = example['tokens']
        tags = example['bioes_tags']
        sentence = example['sentence']
        
        # Для negative examples не должно быть CAUSE/EFFECT тегов
        if example['type'] == 'negative':
            if any('CAUSE' in tag or 'EFFECT' in tag for tag in tags):
                print(f"❌ Negative example содержит causal теги: {sentence}")
                return False
            return True
        
        # Для causal examples должны быть оба тега
        has_cause = any('CAUSE' in tag for tag in tags)
        has_effect = any('EFFECT' in tag for tag in tags)
        
        if not has_cause:
            print(f"❌ Не найдена причина в: {sentence}")
            return False
        if not has_effect:
            print(f"❌ Не найдено следствие в: {sentence}")
            return False
            
        return True

    def generate_dataset(self, num_examples=1000):
        """Генерация небольшого датасета для тестирования"""
        balance_ratio = {'direct': 0.3, 'reverse': 0.3, 'implicit': 0.25, 'negative': 0.15}
        dataset = []
        max_attempts = num_examples * 3
        attempts = 0
        
        print("🔍 Генерация тестового датасета (1000 примеров)...")
        
        while len(dataset) < num_examples and attempts < max_attempts:
            attempts += 1
            
            # Выбираем тип примера согласно балансу
            rand_val = random.random()
            if rand_val < balance_ratio['direct']:
                example_data = self.generate_direct_causal()
            elif rand_val < balance_ratio['direct'] + balance_ratio['reverse']:
                example_data = self.generate_reverse_causal()
            elif rand_val < balance_ratio['direct'] + balance_ratio['reverse'] + balance_ratio['implicit']:
                example_data = self.generate_implicit_causal()
            else:
                example_data = self.generate_negative_example()
            
            example = {
                'sentence': example_data[0],
                'tokens': example_data[1],
                'bioes_tags': example_data[2],
                'type': example_data[3]
            }
            
            # Проверяем корректность с подробным выводом
            if self.validate_example(example):
                dataset.append(example)
                print(f"✅ Пример {len(dataset)}: {example['type']} - {example['sentence']}")
            else:
                print(f"🔄 Попытка {attempts}: пример отклонен")
        
        print(f"\n📊 Итог: {len(dataset)} валидных примеров из {attempts} попыток")
        return dataset

    def save_to_txt(self, dataset, filename):
        """Сохраняет датасет с подробной информацией о разметке"""
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("ТЕСТОВЫЙ ДАТАСЕТ МЕДИЦИНСКИХ ПРИЧИННО-СЛЕДСТВЕННЫХ СВЯЗЕЙ\n")
            f.write("=" * 70 + "\n\n")
            
            for i, example in enumerate(dataset):
                f.write(f"ПРИМЕР {i+1} ({example['type'].upper()})\n")
                f.write(f"Предложение: {example['sentence']}\n")
                f.write("Токены:      " + " ".join([f"{token:<15}" for token in example['tokens']]) + "\n")
                f.write("BIOES-теги:  " + " ".join([f"{tag:<15}" for tag in example['bioes_tags']]) + "\n")
                
                # Подсветка разметки
                f.write("Визуализация: ")
                for word, tag in zip(example['tokens'], example['bioes_tags']):
                    if tag != 'O':
                        f.write(f"[{word}/{tag}] ")
                    else:
                        f.write(f"{word} ")
                f.write("\n")
                
                # Проверка корректности
                is_valid = self.validate_example(example)
                f.write(f"Статус: {'✅ КОРРЕКТНО' if is_valid else '❌ ОШИБКА'}\n")
                f.write("-" * 70 + "\n\n")

    def detailed_analysis(self, dataset):
        """Детальный анализ датасета"""
        print("\n" + "="*70)
        print("ДЕТАЛЬНЫЙ АНАЛИЗ ДАТАСЕТА")
        print("="*70)
        
        error_count = 0
        type_stats = {}
        
        for i, example in enumerate(dataset):
            type_stats[example['type']] = type_stats.get(example['type'], 0) + 1
            
            if not self.validate_example(example):
                error_count += 1
                print(f"\n❌ ОШИБКА в примере {i+1}:")
                print(f"   Тип: {example['type']}")
                print(f"   Предложение: {example['sentence']}")
                print(f"   Токены: {example['tokens']}")
                print(f"   Теги: {example['bioes_tags']}")
        
        print(f"\n📊 СТАТИСТИКА:")
        print(f"Всего примеров: {len(dataset)}")
        print(f"Ошибок: {error_count}")
        for t, count in type_stats.items():
            percentage = (count / len(dataset)) * 100
            print(f"- {t}: {count} примеров ({percentage:.1f}%)")
        
        return error_count

if __name__ == "__main__":
    generator = MedicalCausalDataGenerator()
    
    # Генерируем только 1000 примеров для тестирования
    dataset = generator.generate_dataset(1000)
    
    # Детальный анализ
    error_count = generator.detailed_analysis(dataset)
    
    # Сохранение
    output_file = "synthetic_medical_bioes_1k.txt"
    generator.save_to_txt(dataset, output_file)
    
    print(f"\n💾 Результаты сохранены в: {output_file}")
    
    if error_count > 0:
        print(f"⚠️  Найдено {error_count} ошибок.")