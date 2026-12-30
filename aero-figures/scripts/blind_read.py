"""Stage a scientific reading locally. Repeat the command after each reply or use --wait SECONDS."""
import argparse
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import tempfile
import time


THUMB, FIRST, SECOND = 'thumbnail.txt', 'first-read.json', 'contrast-read.json'
PROBE = 'contrast.json'
IMAGES = ('structure-small.png', 'structure-gray.png', 'small.png', 'colour.png')
FAMILIES = 'plot field statistics mesh architecture roadmap mechanism method mixed other unclear'.split()
FIELDS = 'reviewer packet_sha256 thumbnail ownership trace family family_basis purpose sequence handoff endpoint ambiguity'


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return sha256(raw).hexdigest()


def read(path):
    check(path.is_file() and not path.is_symlink(), 'Missing or unsafe handoff file')
    return path.read_bytes()


def publish(path, raw):
    """Publish complete bytes once. Never link the reader to an original."""
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        temp.write(raw)
    try:
        os.link(temp.name, path)
    finally:
        os.unlink(temp.name)


def record(raw, fields=''):
    def unique(pairs):
        check(len(dict(pairs)) == len(pairs), 'Duplicate JSON key')
        return dict(pairs)

    data = json.loads(raw.decode('utf8'), object_pairs_hook=unique)
    check(isinstance(data, dict), 'Expected a JSON object')
    for key in fields.split():
        value = data.get(key)
        check(isinstance(value, str) and value.strip().lower() not in
              {'', 'tbd', 'todo', '...', 'n/a', 'pass', 'yes', 'ok'}, 'Explain ' + key)
    return data


def validate(key, first, second=None):
    reader = record(first, FIELDS)
    check(reader['packet_sha256'] == key, 'First reading belongs to another packet')
    check(reader['family'] in FAMILIES, 'Use a neutral family or unclear')
    if second is None:
        return
    validate_contrast(key, reader['reviewer'], digest(first), second)


def validate_contrast(key, reviewer, first_hash, second):
    reply = record(second, 'choice location evidence difference')
    check(reply.get('reviewer') == reviewer and reply.get('packet_sha256') == key
          and reply.get('first_read_sha256') == first_hash, 'Contrast reading does not match')
    check(reply['choice'] in ('A', 'B', 'both', 'neither', 'unclear')
          and isinstance(reply.get('distinguishable'), bool), 'Invalid contrast response format')
    return reply


def verify_if_present(job):
    """A helper session must finish with the original bytes. Leave other review paths alone."""
    proof = Path(job) / 'proof'
    root = proof / '.blind'
    if not os.path.lexists(root):
        return
    check(root.is_dir() and not root.is_symlink(), 'Invalid blind archive')
    packet = read(proof / 'packet.json')
    key = digest(packet)
    archive = root / key
    if not os.path.lexists(archive):
        return
    check(archive.is_dir() and not archive.is_symlink(), 'Invalid reading archive')
    names = [FIRST, SECOND] if 'proof/' + PROBE in record(packet) else [FIRST]
    check(SECOND in names or not os.path.lexists(proof / SECOND), 'Unexpected contrast reading')
    saved = {name: read(archive / name) for name in [THUMB, *names]}
    check(record(read(archive / 'sealed.json')) == {n: digest(raw) for n, raw in saved.items()},
          'Incomplete or changed blind archive')
    check(all(read(proof / name) == saved[name] for name in names), 'Changed frozen reading')
    validate(key, saved[FIRST], saved.get(SECOND))


def step(job, directory):
    """Advance one stage. Return the next required filename, or None when sealed."""
    job = Path(job).resolve()
    directory = Path(directory)
    check(not directory.is_symlink() and not directory.resolve().is_relative_to(job),
          'Use a new, neutral directory outside the job')
    directory = directory.resolve()
    proof = job / 'proof'
    check(not proof.is_symlink() and not (proof / '.blind').is_symlink(), 'Invalid proof directory')
    check(not any(os.path.lexists(p) for p in (proof / FIRST, proof / SECOND, job / 'verdict.json',
                                               job / 'referee.md')), 'Preserve the existing reading or review')
    raw = read(proof / 'packet.json')
    key, packet = digest(raw), record(raw)
    archive = proof / '.blind' / key
    check(not archive.is_symlink(), 'Invalid reading archive')
    contrast = 'proof/' + PROBE in packet
    check(contrast == os.path.lexists(proof / PROBE), 'Unbound contrast file')
    # Only these anonymous assets may leave the job. The full bundle is checked at acceptance.
    assets = {'packet-id': (key + '\n').encode('ascii')}
    sources = {f'{i}.png': name for i, name in enumerate(IMAGES, 1)}
    if contrast:
        sources[PROBE] = PROBE
    for alias, name in sources.items():
        data = read(proof / name)
        check(digest(data) == packet.get('proof/' + name), 'Stale or unbound reading material')
        assets[alias] = data
    if contrast:
        pair = record(assets[PROBE], 'A B')
        check(set(pair) == {'A', 'B'} and pair['A'] != pair['B'], 'Expected only two alternatives')

    fresh = not archive.exists()
    if fresh:
        check(not directory.exists(), 'Anonymous directory must be new')
        archive.mkdir(mode=0o700, parents=True)
        directory.mkdir(mode=0o700, parents=True)
    check(directory.is_dir(), 'Use the original anonymous directory')
    stat = directory.stat()
    binding = digest(os.fsencode(directory) + f'/{stat.st_dev}/{stat.st_ino}'.encode()).encode()
    if fresh:
        publish(archive / 'directory', binding)
        for name in ('packet-id', '1.png', '2.png'):
            publish(directory / name, assets[name])
        return THUMB

    check(read(archive / 'directory') == binding, 'Resume with the original directory')
    pending = THUMB
    released = ['packet-id', '1.png', '2.png']
    if (archive / THUMB).exists():
        pending = FIRST
        released += [THUMB, '3.png', '4.png']
    if (archive / FIRST).exists():
        check(contrast and pending == FIRST, 'Invalid handoff sequence')
        pending = SECOND
        released += [FIRST, PROBE]
    check({p.name for p in directory.iterdir()} <= {*released, pending, '.DS_Store'},
          'Unexpected or premature files in anonymous directory')
    for name in released:
        expected = assets[name] if name in assets else read(archive / name)
        check(read(directory / name) == expected, 'Changed anonymous material or frozen reply')
    if not os.path.lexists(directory / pending):
        return pending
    check((directory / pending).lstat().st_mtime_ns >= (directory / released[-1]).stat().st_mtime_ns,
          'Reply predates the release')
    answer = read(directory / pending)
    if pending == THUMB:
        check(answer.decode('utf8').strip(), 'Empty thumbnail observation')
        publish(archive / THUMB, answer)
        for name in ('3.png', '4.png'):
            publish(directory / name, assets[name])
        return FIRST
    if pending == FIRST:
        validate(key, answer)
        publish(archive / FIRST, answer)
        if contrast:
            publish(directory / PROBE, assets[PROBE])
            return SECOND
    else:
        validate(key, read(archive / FIRST), answer)
        publish(archive / SECOND, answer)
    check(read(proof / 'packet.json') == raw, 'Changed packet during handoff')
    hashes = {THUMB: digest(read(archive / THUMB))}
    for name in ([FIRST, SECOND] if contrast else [FIRST]):
        data = read(archive / name)
        publish(proof / name, data)
        hashes[name] = digest(data)
    publish(archive / 'sealed.json', json.dumps(hashes).encode())
    verify_if_present(job)
    return None


def release(job, destination):
    """Stage the scientific packet only after the anonymous handoff is sealed."""
    job=Path(job).resolve()
    destination=Path(destination).resolve()
    check(not destination.is_relative_to(job) and not destination.exists(),'Use a fresh science directory outside the job')
    proof=job/'proof'
    raw=read(proof/'packet.json')
    key=digest(raw)
    check((proof/'.blind'/key/'sealed.json').is_file(),'Seal the blind reading before scientific disclosure')
    verify_if_present(job)
    packet=record(raw)
    names=[FIRST,SECOND] if 'proof/'+PROBE in packet else [FIRST]
    excluded={'rules','skill','concept','review-history','.blind'}
    reserved={'visual-review.json','verdict.json','referee.md','.visual-packet',FIRST,SECOND}
    destination.mkdir(parents=True)
    for name,expected in packet.items():
        rel=Path(name)
        check(rel.parts and not rel.is_absolute() and '..' not in rel.parts,'Invalid review path')
        if rel.parts[0] in excluded or rel.name in reserved:
            continue
        src=job/rel
        check(src.resolve()==src,'Indirect packet path')
        data=read(src)
        check(digest(data)==expected,'Stale scientific review input '+name)
        dst=destination/rel
        dst.parent.mkdir(parents=True,exist_ok=True)
        publish(dst,data)
    for name in names:
        publish(destination/'proof'/name,read(proof/'.blind'/key/name))
    check(read(proof/'packet.json')==raw,'Changed packet during disclosure')
    verify_if_present(job)
    publish(destination/'proof/packet.json',raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('job', type=Path)
    parser.add_argument('neutral_dir', type=Path, help='New science directory when using --release')
    parser.add_argument('--release',action='store_true',help='After sealing, stage a separate scientific evidence copy')
    parser.add_argument('--wait', type=float, default=0, metavar='SECONDS', help='Total polling budget')
    args = parser.parse_args()
    if not math.isfinite(args.wait) or args.wait < 0:
        parser.error('Use a finite nonnegative timeout')
    if args.release:
        release(args.job,args.neutral_dir)
        print('Scientific packet staged without production records.')
        return
    deadline = time.monotonic() + args.wait
    while pending := step(args.job, args.neutral_dir):
        print('Awaiting', pending, flush=True)
        if not args.wait:
            return
        while not os.path.lexists(args.neutral_dir / pending):
            left = deadline - time.monotonic()
            if left <= 0:
                raise SystemExit('Timed out. Resume with the same command.')
            time.sleep(min(left, 0.25))
    print('Reading sealed. No verdict issued.')


if __name__ == '__main__':
    try:
        main()
    except ValueError as exc:
        raise SystemExit(str(exc))
    except OSError:
        raise SystemExit('File unavailable or already present. Check the handoff before resuming.')
