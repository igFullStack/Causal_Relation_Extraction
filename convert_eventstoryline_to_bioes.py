import os
import xml.etree.ElementTree as ET
import re

def tokenize(text):
    return re.findall(r"\w+|[^\w\s]", text)

def parse_eventstoryline(folder_path, output_file):
    def find_all_xml_files(folder_path):
        xml_files = []
        for rootdir, _, files in os.walk(folder_path):
            for fname in files:
                if fname.endswith('.xml') or fname.endswith('.xml.xml'):
                    xml_files.append(os.path.join(rootdir, fname))
        return xml_files

    with open(output_file, 'w', encoding='utf-8') as fout:
        xml_files = find_all_xml_files(folder_path)
        for fpath in xml_files:
            try:
                tree = ET.parse(fpath)
                root = tree.getroot()
                # Собираем все токены по предложениям и по t_id
                tokens_by_sent = {}
                tokens_by_tid = {}
                for token in root.findall('.//token'):
                    sent_id = token.attrib['sentence']
                    word = token.text
                    tid = token.attrib['t_id']
                    if sent_id not in tokens_by_sent:
                        tokens_by_sent[sent_id] = []
                    tokens_by_sent[sent_id].append((tid, word))
                    tokens_by_tid[tid] = (sent_id, word)
                # Собираем события по m_id (все ACTION_*)
                events = {}
                markables = root.find('.//Markables')
                if markables is not None:
                    for markable in markables:
                        if markable.tag.startswith('ACTION_'):
                            m_id = markable.attrib['m_id']
                            t_ids = [ta.attrib['t_id'] for ta in markable.findall('.//token_anchor')]
                            events[m_id] = t_ids
                # Собираем все каузальные связи по предложениям
                causal_by_sent = {}
                for plink in root.findall('.//PLOT_LINK'):
                    if plink.attrib.get('CAUSES','FALSE') == 'TRUE' or plink.attrib.get('CAUSED_BY','FALSE') == 'TRUE':
                        source_id = plink.find('source').attrib['m_id']
                        target_id = plink.find('target').attrib['m_id']
                        source_tids = events.get(source_id, [])
                        target_tids = events.get(target_id, [])
                        if not source_tids or not target_tids:
                            continue
                        # Получаем sentence id по первому токену source
                        sent_id = None
                        for tid in source_tids:
                            if tid in tokens_by_tid:
                                sent_id = tokens_by_tid[tid][0]
                                break
                        if not sent_id:
                            continue
                        if sent_id not in causal_by_sent:
                            causal_by_sent[sent_id] = []
                        causal_by_sent[sent_id].append((source_tids, target_tids))
                # Для каждого предложения формируем BIOES
                for sent_id, token_list in tokens_by_sent.items():
                    tokens = [w for tid, w in token_list]
                    tags = ['O'] * len(tokens)
                    # Если есть каузальные связи — разметить
                    if sent_id in causal_by_sent:
                        for source_tids, target_tids in causal_by_sent[sent_id]:
                            def get_span_indices(tid_list):
                                idxs = []
                                for tid in tid_list:
                                    for i, (tok_tid, _) in enumerate(token_list):
                                        if tok_tid == tid:
                                            idxs.append(i)
                                return idxs
                            # BIOES для причины
                            cause_idxs = get_span_indices(source_tids)
                            if cause_idxs:
                                if len(cause_idxs) == 1:
                                    tags[cause_idxs[0]] = 'S-CAUSE'
                                else:
                                    tags[cause_idxs[0]] = 'B-CAUSE'
                                    for i in cause_idxs[1:-1]:
                                        tags[i] = 'I-CAUSE'
                                    tags[cause_idxs[-1]] = 'E-CAUSE'
                            # BIOES для следствия
                            effect_idxs = get_span_indices(target_tids)
                            if effect_idxs:
                                if len(effect_idxs) == 1:
                                    tags[effect_idxs[0]] = 'S-EFFECT'
                                else:
                                    tags[effect_idxs[0]] = 'B-EFFECT'
                                    for i in effect_idxs[1:-1]:
                                        tags[i] = 'I-EFFECT'
                                    tags[effect_idxs[-1]] = 'E-EFFECT'
                    fout.write(' '.join([f'{w}/{t}' for w, t in zip(tokens, tags)]) + '\n')
            except Exception as e:
                print(f'Ошибка в файле {fpath}: {e}')

if __name__ == "__main__":
    folder = r"E:\_АСПИРАНТУРА\Model1\EventStoryLine-master\annotated_data\v1.5"
    parse_eventstoryline(folder, 'eventstoryline_bioes.txt')
