#!/usr/bin/env python3
"""Local validation, private backup and checked artwork import for rooted LG TVs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import tarfile
import tempfile

ID = re.compile(r'^[a-z0-9]{6,32}$')
HOST = re.compile(r'^[A-Za-z0-9][A-Za-z0-9.-]{0,252}$')
HOOKS = ['var/lib/webosbrew/init.d/50-tvweb', 'var/lib/webosbrew/init.d/20-tvweb-services']


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def validate_host(host):
    if not HOST.fullmatch(host) or '..' in host:
        raise ValueError('Use an IPv4 address or DNS hostname. IPv6 is currently unsupported.')
    return host


def ssh_args(host, command):
    return ['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=10',
            '-o', 'StrictHostKeyChecking=yes', 'root@' + validate_host(host), command]


def remote(host, command, **kwargs):
    result = subprocess.run(ssh_args(host, command), check=True, **kwargs)
    return result


def verify_art(folder):
    folder = Path(folder).resolve()
    entries = json.loads((folder / 'catalogue.json').read_text())
    trusted = json.loads((Path(__file__).resolve().parents[1] / 'art-catalogue.json').read_text())
    if entries != trusted:
        raise ValueError('Artwork catalogue does not match this repository release.')
    if not isinstance(entries, list) or len(entries) != 415:
        raise ValueError('Expected the complete 415-work release catalogue.')
    seen = set()
    for entry in entries:
        ident = entry.get('id', '')
        if not ID.fullmatch(ident) or ident in seen:
            raise ValueError('Invalid or duplicate painting ID.')
        seen.add(ident)
        if entry.get('license') not in ('CC0', 'Public domain'):
            raise ValueError('Unexpected artwork license.')
        for group in ('displays', 'originals', 'glass', 'thumbnails'):
            path = folder / group / (ident + '.jpg')
            record = entry[group]
            if path.is_symlink() or path.stat().st_size != record['bytes'] or digest(path) != record['sha256']:
                raise ValueError('Artwork integrity mismatch for ' + ident + ' ' + group)
        label = folder / 'labels' / (ident + '.json')
        if label.is_symlink() or digest(label) != entry['labelSha256']:
            raise ValueError('Label integrity mismatch for ' + ident)
        data = json.loads(label.read_text())
        if not isinstance(data, dict) or not data.get('title') or not data.get('artist'):
            raise ValueError('Invalid artwork label for ' + ident)
    return folder, entries


def inspect_archive(path):
    with tarfile.open(path, 'r:gz') as archive:
        for member in archive:
            p = Path(member.name)
            if p.is_absolute() or '..' in p.parts:
                raise ValueError('Unsafe backup archive member.')
            if member.islnk() and (Path(member.linkname).is_absolute() or '..' in Path(member.linkname).parts):
                raise ValueError('Unsafe backup hardlink.')


def backup(host, output):
    output = Path(output).resolve()
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    os.chmod(output, 0o700)
    inventory = """printf 'Glasshouse state\n';
if [ -d /var/lib/tvweb ]; then printf 'existing\n'; else printf 'absent\n'; fi
printf 'Model and version\n';
luna-send -n 1 -f luna://com.webos.service.tv.systemproperty/getSystemInfo '{"keys":["modelName","firmwareVersion","sdkVersion"]}' 2>/dev/null || true
printf '\nStartup hook\n'; ls -l /var/lib/webosbrew/init.d/50-tvweb /var/lib/webosbrew/init.d/20-tvweb-services 2>/dev/null || true
"""
    with (output / 'inventory.txt').open('wb') as f:
        remote(host, inventory, stdout=f)
    # A missing installation is represented by an empty archive made locally.
    command = "cd /; set --; [ ! -d var/lib/tvweb ] || set -- \"$@\" var/lib/tvweb; "
    for hook in HOOKS:
        command += '[ ! -f ' + hook + ' ] || set -- "$@" ' + hook + '; '
    command += 'if [ "$#" -eq 0 ]; then printf TVWEB_EMPTY_BACKUP; else tar -czf - "$@"; fi'
    archive = output / 'state.tar.gz'
    with archive.open('wb') as f:
        remote(host, command, stdout=f)
    if archive.stat().st_size == len(b"TVWEB_EMPTY_BACKUP") and archive.read_bytes() == b"TVWEB_EMPTY_BACKUP":
        with tarfile.open(archive, "w:gz"):
            pass
    inspect_archive(archive)
    receipt = {'archive': 'state.tar.gz', 'sha256': digest(archive),
               'bytes': archive.stat().st_size,
               'scope': 'Existing Glasshouse state and its known Homebrew startup hook. No firmware image.'}
    (output / 'receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
    for path in output.iterdir():
        os.chmod(path, 0o600)
    return output


def make_payload(folder, entries, path):
    with tarfile.open(path, 'w', format=tarfile.USTAR_FORMAT) as archive:
        sums = []
        for entry in entries:
            ident = entry['id']
            for group, destination, expected in [('displays', 'art-home-pictures/' + ident + '.jpg', entry['displays']['sha256']),
                                                  ('labels', 'art-pictures/' + ident + '.json', entry['labelSha256']),
                                                  ('glass', 'art-glass-pictures/' + ident + '.jpg', entry['glass']['sha256']),
                                                  ('thumbnails', 'art-thumbnails/' + ident + '.jpg', entry['thumbnails']['sha256'])]:
                source = folder / group / Path(destination).name
                metadata = archive.gettarinfo(str(source), destination)
                metadata.uid = metadata.gid = 0
                metadata.uname = metadata.gname = ''
                metadata.mode = 0o644
                metadata.mtime = 0
                with source.open('rb') as f:
                    archive.addfile(metadata, f)
                sums.append(expected + '  ' + destination)
        content = ('\n'.join(sums) + '\n').encode()
        import io
        meta = tarfile.TarInfo('SHA256SUMS'); meta.size = len(content); meta.mode = 0o644
        archive.addfile(meta, io.BytesIO(content))


def install_command(required):
    # No dynamic filenames from the TV or shell values from artwork labels are executed.
    return r"""set -eu
D=/var/lib/tvweb
[ -f "$D/tvweb.js" ] && [ -x "$D/tvwebctl" ] || { echo 'Install the service first' >&2; exit 1; }
for d in art-home-pictures art-pictures art-glass-pictures art-thumbnails; do [ ! -L "$D/$d" ] || { echo "Refusing a symbolic-link artwork directory" >&2; exit 1; }; done
command -v sha256sum >/dev/null
command -v mktemp >/dev/null
free=$(df -Pk "$D" | tail -1 | awk '{print $4}')
[ "$free" -ge REQUIRED ] || { echo 'Insufficient TV storage' >&2; exit 1; }
S=$(mktemp -d "$D/.art-import.XXXXXX")
stopped=0
cleanup() { if [ "$stopped" = 1 ]; then "$D/tvwebctl" start >/dev/null 2>&1 || true; fi; find "$S" -type f -exec rm -f '{}' \; 2>/dev/null || true; find "$S" -depth -type d -exec rmdir '{}' \; 2>/dev/null || true; }
trap cleanup EXIT
# Files are generated from a verified, fixed-path local payload.
tar -xf - -C "$S"
cd "$S"
sha256sum -c SHA256SUMS >/dev/null
# Check every destination before any file is installed.
for f in art-home-pictures/*.jpg art-pictures/*.json art-glass-pictures/*.jpg art-thumbnails/*.jpg; do
  if [ -L "$D/$f" ]; then echo 'Refusing a symbolic-link destination' >&2; exit 1; fi
  if [ -e "$D/$f" ] && ! cmp -s "$f" "$D/$f"; then echo 'Conflicting artwork already exists. Nothing imported.' >&2; exit 1; fi
done
for f in art-home-pictures/*.jpg; do
  n=${f##*/}
  if [ -L "$D/art-pictures/$n" ]; then echo 'Refusing a symbolic-link destination' >&2; exit 1; fi
  if [ -e "$D/art-pictures/$n" ] && ! cmp -s "$f" "$D/art-pictures/$n"; then echo 'Conflicting screensaver artwork exists. Nothing imported.' >&2; exit 1; fi
done
# Both directories must be ordinary directories on the same filesystem.
for d in art-home-pictures art-pictures art-glass-pictures art-thumbnails; do [ ! -L "$D/$d" ] || exit 1; mkdir -p "$D/$d"; done
stopped=1
"$D/tvwebctl" stop >/dev/null
for f in art-home-pictures/*.jpg art-pictures/*.json art-glass-pictures/*.jpg art-thumbnails/*.jpg; do
  [ -e "$D/$f" ] || mv "$f" "$D/$f"
done
for f in $(awk '$2 ~ /^art-home-pictures\// {print $2}' SHA256SUMS); do
  n=${f##*/}
  f="$D/$f"
  # Existing same-content files stay unchanged. New saver files share storage.
  [ -e "$D/art-pictures/$n" ] || ln "$f" "$D/art-pictures/$n"
done
cp SHA256SUMS "$D/art-import-sha256.txt"
cd "$D"
sha256sum -c art-import-sha256.txt >/dev/null
"$D/tvwebctl" start >/dev/null
stopped=0
printf 'Artwork imported and SHA-256 verified. Configure Picture frame in the dashboard.\n'
""".replace('REQUIRED', str(required))


def import_art(host, folder, output):
    folder, entries = verify_art(folder)
    saved = backup(host, output)
    size = sum(e['displays']['bytes'] + e['glass']['bytes'] + e['thumbnails']['bytes'] + (folder / 'labels' / (e['id'] + '.json')).stat().st_size for e in entries)
    required = (size + 1024 * 1024 - 1) // 1024 + 100 * 1024
    with tempfile.TemporaryDirectory(prefix='fuckthistv-art-') as temp:
        payload = Path(temp) / 'payload.tar'
        make_payload(folder, entries, payload)
        with payload.open('rb') as stream:
            remote(host, install_command(required), stdin=stream)
    print('Private backup saved to ' + str(saved))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    check = commands.add_parser('verify-art'); check.add_argument('--art', required=True)
    save = commands.add_parser('backup'); save.add_argument('--tv', required=True); save.add_argument('--output', required=True)
    load = commands.add_parser('import-art'); load.add_argument('--tv', required=True); load.add_argument('--art', required=True); load.add_argument('--backup', required=True)
    args = parser.parse_args()
    try:
        if args.command == 'verify-art':
            _, entries = verify_art(args.art); print(str(len(entries)) + ' paintings verified.')
        elif args.command == 'backup':
            print('Private backup saved to ' + str(backup(args.tv, args.output)))
        else:
            import_art(args.tv, args.art, args.backup)
    except subprocess.CalledProcessError as error:
        parser.exit(1, 'Failed. The TV command exited with status ' + str(error.returncode) + '. See the message above.\n')
    except (ValueError, OSError, KeyError, TypeError, tarfile.TarError) as error:
        parser.exit(1, 'Failed. ' + str(error) + '\n')


if __name__ == '__main__':
    main()
