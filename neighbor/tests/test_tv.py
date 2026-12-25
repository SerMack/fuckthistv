import importlib.util
import io
from pathlib import Path
import subprocess
import shutil
import tarfile
import tempfile
import unittest
from unittest.mock import patch
spec = importlib.util.spec_from_file_location('tv', Path(__file__).parents[1] / 'tv.py')
tv = importlib.util.module_from_spec(spec); spec.loader.exec_module(tv)

class TVTests(unittest.TestCase):
    def test_catalogue_must_match_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp); (path/'catalogue.json').write_text('[]')
            with self.assertRaisesRegex(ValueError, 'does not match'):
                tv.verify_art(path)
    def test_hosts(self):
        for name in ('192.0.2.50', 'living-room.local'):
            self.assertEqual(tv.validate_host(name), name)
        for name in ('-oProxyCommand=bad', 'tv;id', 'tv\nreboot', 'bad..host', '::1', ''):
            with self.assertRaises(ValueError): tv.validate_host(name)
    def test_ssh_requires_existing_host_key(self):
        args = tv.ssh_args('192.0.2.50', 'true')
        self.assertIn('StrictHostKeyChecking=yes', args)
        self.assertIn('BatchMode=yes', args)
    def test_unsafe_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'state.tar.gz'
            with tarfile.open(path, 'w:gz') as archive:
                meta = tarfile.TarInfo('../escape');meta.size = 1
                archive.addfile(meta, io.BytesIO(b'x'))
            with self.assertRaises(ValueError): tv.inspect_archive(path)
    def test_valid_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'state.tar.gz'
            with tarfile.open(path, 'w:gz') as archive:
                meta = tarfile.TarInfo('var/lib/tvweb/config.json');meta.size = 2
                archive.addfile(meta, io.BytesIO(b'{}'))
            tv.inspect_archive(path)
    def test_remote_shell_parses(self):
        script = tv.install_command(123456)
        self.assertIsNotNone(shutil.which('sh'))
        for shell in ('bash', 'zsh', 'sh'):
            if shutil.which(shell) is None:
                continue
            subprocess.run([shell, '-n'], input=script.encode(), check=True)
        self.assertLess(script.index('Conflicting artwork'), script.index('"$D/tvwebctl" stop'))
        self.assertNotIn('REQUIRED', script)
    def test_backup_failure_blocks_import(self):
        with patch.object(tv, 'verify_art', return_value=(Path('.'), [])), patch.object(tv, 'backup', side_effect=OSError('no SSH')), patch.object(tv, 'remote') as remote:
            with self.assertRaises(OSError): tv.import_art('192.0.2.50', '.', 'private')
            remote.assert_not_called()
    def test_payload_has_no_host_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); (root/'displays').mkdir(); (root/'labels').mkdir(); (root/'glass').mkdir(); (root/'thumbnails').mkdir()
            (root/'displays/abcdef.jpg').write_bytes(b'jpeg'); (root/'labels/abcdef.json').write_bytes(b'{}')
            (root/'glass/abcdef.jpg').write_bytes(b'glass'); (root/'thumbnails/abcdef.jpg').write_bytes(b'thumb')
            entries = [{'glass':{'sha256':tv.digest(root/'glass/abcdef.jpg')},'thumbnails':{'sha256':tv.digest(root/'thumbnails/abcdef.jpg')},'id':'abcdef','displays':{'sha256':tv.digest(root/'displays/abcdef.jpg')},'labelSha256':tv.digest(root/'labels/abcdef.json')}]
            tv.make_payload(root, entries, root/'payload.tar')
            with tarfile.open(root/'payload.tar') as archive:
                self.assertEqual(archive.getnames(), ['art-home-pictures/abcdef.jpg','art-pictures/abcdef.json','art-glass-pictures/abcdef.jpg','art-thumbnails/abcdef.jpg','SHA256SUMS'])
                for meta in archive: self.assertEqual((meta.uid,meta.gid,meta.uname,meta.gname),(0,0,'',''))

    def test_boot_hooks_match_installer(self):
        source = (Path(__file__).parents[2] / 'server/deploy.sh').read_text()
        self.assertIn('/' + tv.HOOKS[0], source)
        self.assertTrue(tv.HOOKS[0].endswith('/50-tvweb'))
        self.assertTrue(tv.HOOKS[1].endswith('/20-tvweb-services'))
    def test_empty_tv_backup(self):
        def fake_remote(host, command, stdout=None, **kwargs):
            if 'tar -czf' in command: stdout.write(b'TVWEB_EMPTY_BACKUP')
            else: stdout.write(b'Glasshouse absent')
        with tempfile.TemporaryDirectory() as tmp, patch.object(tv, 'remote', side_effect=fake_remote):
            saved = tv.backup('192.0.2.50', Path(tmp)/'private')
            self.assertEqual(saved.stat().st_mode & 0o777, 0o700)
            with tarfile.open(saved/'state.tar.gz') as archive: self.assertEqual(archive.getnames(), [])
            self.assertEqual((saved/'state.tar.gz').stat().st_mode & 0o777,0o600)

class ImportIntegrationTests(unittest.TestCase):
    def payload(self, root):
        for folder in ('displays','labels','glass','thumbnails'):
            (root/folder).mkdir()
            (root/folder/('abcdef.json' if folder=='labels' else 'abcdef.jpg')).write_bytes(folder.encode())
        entries=[{'id':'abcdef','displays':{'sha256':tv.digest(root/'displays/abcdef.jpg')},'glass':{'sha256':tv.digest(root/'glass/abcdef.jpg')},'thumbnails':{'sha256':tv.digest(root/'thumbnails/abcdef.jpg')},'labelSha256':tv.digest(root/'labels/abcdef.json')}]
        tv.make_payload(root,entries,root/'payload.tar')
        return root/'payload.tar'
    def state(self, root):
        state=root/'state';state.mkdir();(state/'tvweb.js').write_text('// fixture')
        (state/'tvwebctl').write_text('#!/bin/sh\nprintf "%s\\n" "$1" >> "'+str(root/'calls')+'"\n')
        (state/'tvwebctl').chmod(0o700)
        return state
    def test_import_hashes_hardlinks_and_cleanup(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);payload=self.payload(root);state=self.state(root)
            command=tv.install_command(1).replace('D=/var/lib/tvweb','D='+str(state))
            result=subprocess.run(['sh','-c',command],input=payload.read_bytes(),capture_output=True)
            self.assertEqual(result.returncode,0,result.stderr.decode())
            self.assertEqual((root/'calls').read_text(),'stop\nstart\n')
            self.assertEqual((state/'art-home-pictures/abcdef.jpg').stat().st_ino,(state/'art-pictures/abcdef.jpg').stat().st_ino)
            self.assertEqual(list(state.glob('.art-import.*')),[])
            self.assertTrue((state/'art-thumbnails/abcdef.jpg').exists())
            self.assertTrue((state/'art-glass-pictures/abcdef.jpg').exists())
    def test_conflict_refused_before_stop(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);payload=self.payload(root);state=self.state(root)
            (state/'art-home-pictures').mkdir();(state/'art-home-pictures/abcdef.jpg').write_bytes(b'keep')
            command=tv.install_command(1).replace('D=/var/lib/tvweb','D='+str(state))
            result=subprocess.run(['sh','-c',command],input=payload.read_bytes(),capture_output=True)
            self.assertNotEqual(result.returncode,0)
            self.assertFalse((root/'calls').exists())
            self.assertEqual((state/'art-home-pictures/abcdef.jpg').read_bytes(),b'keep')
            self.assertEqual(list(state.glob('.art-import.*')),[])

if __name__ == '__main__': unittest.main()
