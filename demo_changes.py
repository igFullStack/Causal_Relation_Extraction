#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Демонстрация изменений в генераторе
"""

from generate_synthetic_bioes_templates_ru import MedicalCausalDataGenerator

def demo_changes():
    """Демонстрирует изменения в генераторе"""
    print("🔧 ДЕМОНСТРАЦИЯ ИЗМЕНЕНИЙ В ГЕНЕРАТОРЕ")
    print("=" * 50)
    
    generator = MedicalCausalDataGenerator()
    
    print("✅ ИЗМЕНЕНИЯ:")
    print("1. Удалена функция generate_implicit_causal()")
    print("2. Обновлен balance_ratio: {'direct': 0.4, 'reverse': 0.4, 'negative': 0.2}")
    print("3. Убрана логика генерации implicit примеров")
    
    print("\n📊 НОВОЕ РАСПРЕДЕЛЕНИЕ:")
    print("- Direct causal (явные прямые связи): 40%")
    print("- Reverse causal (явные обратные связи): 40%") 
    print("- Negative (без каузальных связей): 20%")
    print("- Implicit (скрытые связи): 0% ❌ ИСКЛЮЧЕНЫ")
    
    print("\n🎯 РЕЗУЛЬТАТ:")
    print("Теперь генератор создает только явные каузальные связи")
    print("и отрицательные примеры для обучения модели")
    
    # Генерируем несколько примеров для демонстрации
    print("\n📝 ПРИМЕРЫ ГЕНЕРАЦИИ:")
    
    # Direct causal
    direct_example = generator.generate_direct_causal()
    print(f"\nDIRECT: {direct_example[0]}")
    print(f"Теги: {direct_example[2]}")
    
    # Reverse causal  
    reverse_example = generator.generate_reverse_causal()
    print(f"\nREVERSE: {reverse_example[0]}")
    print(f"Теги: {reverse_example[2]}")
    
    # Negative
    negative_example = generator.generate_negative_example()
    print(f"\nNEGATIVE: {negative_example[0]}")
    print(f"Теги: {negative_example[2]}")

if __name__ == "__main__":
    demo_changes()
