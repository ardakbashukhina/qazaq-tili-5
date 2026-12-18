from pathlib import Path
import hashlib, io, json, zipfile

package = b''.join(p.read_bytes() for p in sorted(Path('package').glob('book.zip.part*')))
assert hashlib.sha256(package).hexdigest() == Path('package/sha256.txt').read_text().strip(), 'Package checksum mismatch'
expected = {f['path']: f for f in json.loads(Path('asset-manifest.json').read_text(encoding='utf-8'))['files']}
target = Path('public')
target.mkdir(exist_ok=True)
with zipfile.ZipFile(io.BytesIO(package)) as book:
    assert set(book.namelist()) == set(expected), 'Unexpected package files'
    for name in book.namelist():
        entry = Path(name)
        assert not entry.is_absolute() and '..' not in entry.parts
        data = book.read(name)
        assert len(data) == expected[name]['bytes']
        assert hashlib.sha256(data).hexdigest() == expected[name]['sha256'], name
        destination = target / entry
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(data)
assert len(expected) == 571
assert len(list((target / 'audio').glob('*.mp3'))) == 545
assert len(list((target / 'images').glob('*.webp'))) == 25
print('Verified all 571 textbook files, including 545 audio recordings and 25 images.')
