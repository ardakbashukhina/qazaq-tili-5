from pathlib import Path
import hashlib
import io
import json
import zipfile

# Keep the verified original media package; index.html carries later interface updates.
package = b''.join(p.read_bytes() for p in sorted(Path('package').glob('book.zip.part*')))
assert hashlib.sha256(package).hexdigest() == Path('package/sha256.txt').read_text().strip(), 'Package checksum mismatch'
expected = {f['path']: f for f in json.loads(Path('asset-manifest.json').read_text(encoding='utf-8'))['files']}
updated_index = Path('index.html').read_bytes()
target = Path('public')
target.mkdir(exist_ok=True)
written = set()

def write_verified(name, data):
    entry = Path(name)
    assert name in expected and name not in written, f'Unexpected or duplicated file: {name}'
    assert not entry.is_absolute() and '..' not in entry.parts
    assert len(data) == expected[name]['bytes'], name
    assert hashlib.sha256(data).hexdigest() == expected[name]['sha256'], name
    destination = target / entry
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(data)
    written.add(name)

with zipfile.ZipFile(io.BytesIO(package)) as book:
    assert set(book.namelist()).issubset(expected), 'Unexpected base package files'
    for name in book.namelist():
        data = updated_index if name == 'index.html' else book.read(name)
        write_verified(name, data)
for file in sorted(Path('teacher-packages').glob('*.zip')):
    with zipfile.ZipFile(file) as slides:
        for name in slides.namelist():
            assert name.startswith('images/teacher-') and name.endswith('.webp')
            write_verified(name, slides.read(name))
for file in sorted(Path('presentations').glob('*.pptx')):
    write_verified(file.as_posix(), file.read_bytes())
assert written == set(expected), 'Missing textbook files'
assert len(list((target / 'audio').glob('*.mp3'))) == 545
assert len(list((target / 'images').glob('*.webp'))) == 137
assert len(list((target / 'presentations').glob('*.pptx'))) == 10
print('Verified all textbook files, 545 audio recordings and 10 unchanged PowerPoint originals.')
