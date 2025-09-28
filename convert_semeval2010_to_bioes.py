import kagglehub
import os

def download_dataset():
    # Скачать последнюю версию датасета
    path = kagglehub.dataset_download("drtoshi/semeval2010-task-8-dataset")
    print("Path to dataset files:", path)
    return path

def convert_to_bioes(input_file, output_file):
    with open(input_file, 'r', encoding='utf-8') as fin, open(output_file, 'w', encoding='utf-8') as fout:
        lines = [line.strip() for line in fin if line.strip()]
        # В датасете обычно: строка с текстом, строка с отношением, пустая строка
        for i in range(0, len(lines), 3):
            if i+1 >= len(lines):
                break
            text_line = lines[i]
            relation_line = lines[i+1]
            relation_type = relation_line.split('(')[0].strip()
            # Определяем роли сущностей только для Cause-Effect
            def extract_entity(text, tag):
                start = text.find(f'<{tag}>')
                end = text.find(f'</{tag}>')
                if start == -1 or end == -1:
                    return None
                return text[start+len(f'<{tag}>'):end].strip()
            import re
            clean_text = text_line.replace('<e1>', '').replace('</e1>', '').replace('<e2>', '').replace('</e2>', '')
            # Токенизация с отделением пунктуации
            tokens = re.findall(r"\w+|[^\w\s]", clean_text)
            tags = ['O'] * len(tokens)
            if relation_type == 'Cause-Effect':
                args = relation_line.split('(')[1].split(')')[0].split(',')
                cause_entity_id = args[0].strip()
                effect_entity_id = args[1].strip()
                cause_span = extract_entity(text_line, cause_entity_id)
                effect_span = extract_entity(text_line, effect_entity_id)
                def mark_bioes(span, label):
                    if not span:
                        return
                    # Токенизация span с отделением пунктуации
                    span_tokens = re.findall(r"\w+|[^\w\s]", span)
                    n = len(span_tokens)
                    for i in range(len(tokens)-n+1):
                        if tokens[i:i+n] == span_tokens:
                            if n == 1:
                                tags[i] = f'S-{label}'
                            else:
                                tags[i] = f'B-{label}'
                                for j in range(1, n-1):
                                    tags[i+j] = f'I-{label}'
                                tags[i+n-1] = f'E-{label}'
                            break
                mark_bioes(cause_span, 'CAUSE')
                mark_bioes(effect_span, 'EFFECT')
            # Для не-каузальных примеров все теги остаются 'O'
            fout.write(' '.join([f'{w}/{t}' for w, t in zip(tokens, tags)]) + '\n')

def main():
    path = download_dataset()
    train_file = os.path.join(path, 'TRAIN_FILE.TXT')
    if os.path.exists(train_file):
        convert_to_bioes(train_file, 'semeval2010_train_bioes.txt')
        print('TRAIN_FILE.TXT сконвертирован в semeval2010_train_bioes.txt')
    else:
        print('TRAIN_FILE.TXT не найден!')

    # Для теста: выберите нужный файл вручную и укажите его имя ниже
    # test_file = os.path.join(path, 'TEST_FILE.TXT')
    # if os.path.exists(test_file):
    #     convert_to_bioes(test_file, 'semeval2010_test_bioes.txt')
    #     print('TEST_FILE.TXT сконвертирован в semeval2010_test_bioes.txt')
    # else:
    #     print('TEST_FILE.TXT не найден!')

    print('Конвертация завершена.')

if __name__ == '__main__':
    main()
