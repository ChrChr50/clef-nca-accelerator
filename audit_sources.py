"""Build a reproducible source inventory; this does not certify semantic review."""
from pathlib import Path
import hashlib, json, re
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
DOWNLOADS = Path('C:/Users/skywa/Downloads')
ARCHIVE = DOWNLOADS / 'Rosen_Clef_Entire_Thread_Reference.txt'
archive = ARCHIVE.read_text(encoding='utf-8-sig')
def normalize(s):
    return re.sub(r'\s+', '', s)
normal_archive = normalize(archive)
entries = []
def entry(path, kind):
    data = path.read_bytes()
    result = dict(path=str(path), kind=kind, bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    if kind != 'pdf':
        content = data.decode('utf-8-sig')
        result.update(lines=len(content.splitlines()), characters=len(content), words=len(content.split()))
        if kind == 'attachment':
            result['exact_text_in_archive'] = content in archive
            result['whitespace_normalized_text_in_archive'] = normalize(content) in normal_archive
        result['headings'] = [{'line':i,'text':line} for i,line in enumerate(content.splitlines(),1) if re.match(r'^#{1,6}\s|^\[USER|^BEGIN |^END ',line)]
    else:
        reader = PdfReader(path)
        result['pages'] = len(reader.pages)
        result['empty_text_pages'] = [i for i,p in enumerate(reader.pages,1) if not (p.extract_text() or '').strip()]
    entries.append(result)
    return result
entry(ARCHIVE, 'archive')
for name in ['architecture_proposal.md','design_specs.md']:
    entry(DOWNLOADS/name,'design')
for path in sorted(Path('C:/Users/skywa/.codex/attachments').glob('*/pasted-text.txt')):
    entry(path,'attachment')
for name in ['(Categories) A. H. Louie - More Than Life Itself_ A Synthetic Continuation in Relational Biology-Ontos Verlag (2009).pdf','computabilityLife.pdf','a-biochemically-realisable-relational-model-of-the-self-3t3as3edd5 (3).pdf','1-s2.0-S0303264723000217-main (1).pdf']:
    entry(DOWNLOADS/name,'pdf')
out = ROOT/'audit'
out.mkdir(exist_ok=True)
(out/'source_inventory.json').write_text(json.dumps({'note':'Machine inventory only. Hashing, extraction and indexing do not establish reading or understanding.', 'sources':entries},ensure_ascii=False,indent=2),encoding='utf-8')
index = ['# Source index', '', 'This is an automatically generated index, not a reading-completion certificate.', '']
for i,e in enumerate(entries,1):
    index += [f"## S{i:02d}: {e['path']}",f"Bytes: {e['bytes']}; SHA256: {e['sha256']}"]
    if 'pages' in e:
        index += [f"PDF pages: {e['pages']}; empty text pages: {e['empty_text_pages']}"]
    else:
        index += [f"Lines: {e['lines']}; words: {e['words']}"]
        index += [f"- L{h['line']}: {h['text']}" for h in e['headings']]
    index += ['']
(out/'source_index.md').write_text('\n'.join(index),encoding='utf-8')
print(json.dumps([{k:v for k,v in e.items() if k!='headings'} for e in entries],ensure_ascii=False,indent=2))
