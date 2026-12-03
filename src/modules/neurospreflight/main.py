"""Fail before partition jobs when the live image or disk inventory changes."""
import json
from pathlib import Path
import re
import subprocess
import libcalamares

DISK_FIELDS = frozenset(('path', 'maj:min', 'size', 'model', 'serial', 'wwn', 'ro', 'type'))
INSTALL_CHOICES = frozenset(('erase', 'replace', 'alongside'))

def pretty_name():
    return "Rechecking storage identity"

def disks(data):
    if not isinstance(data, dict) or not isinstance(data.get('blockdevices'), list):
        raise ValueError('Invalid block device inventory')
    result = []
    paths = set()
    for device in data['blockdevices']:
        if not isinstance(device, dict) or not isinstance(device.get('type'), str):
            raise ValueError('Invalid block device entry')
        if device['type'] != 'disk':
            continue
        if not DISK_FIELDS.issubset(device):
            raise ValueError('Incomplete disk identity')
        path = device['path']
        if (not isinstance(path, str) or not path.startswith('/dev/') or path == '/dev/'
                or path in paths or not isinstance(device['maj:min'], str)
                or not re.fullmatch(r'\d+:\d+', device['maj:min'])
                or type(device['size']) is not int or device['size'] <= 0
                or type(device['ro']) not in (bool, int) or device['ro'] not in (0, 1)
                or any(device[key] is not None and not isinstance(device[key], str)
                       for key in ('model', 'serial', 'wwn'))):
            raise ValueError('Invalid disk identity')
        paths.add(path)
        result.append(device)
    return sorted(result, key=lambda d: d['path'])

def run():
    snapshot = Path('/run/neuros-installer/disks.json')
    if not snapshot.is_file() or not Path('/run/archiso/bootmnt/neuros/x86_64/airootfs.sfs').is_file():
        return ('Launch verification failed', 'Start installation through Install NeurOS in the live session.')
    try:
        current = disks(json.loads(subprocess.check_output(['lsblk', '--json', '--bytes', '--nodeps', '--output', 'PATH,MAJ:MIN,SIZE,MODEL,SERIAL,WWN,RO,TYPE'])))
        original = disks(json.loads(snapshot.read_text()))
    except (OSError, subprocess.SubprocessError, UnicodeError, ValueError):
        return ('Storage verification failed', 'Could not verify disk identities. Restart the installer and review the disks.')
    if current != original:
        return ('Storage changed', 'Restart the installer and review the disk operations again.')
    if not any(not device['ro'] for device in current):
        return ('No writable disk', 'Attach a writable installation disk and restart the installer.')
    choice = libcalamares.globalstorage.value('partitionChoices')
    if (not isinstance(choice, dict) or not isinstance(choice.get('install'), str)
            or choice['install'] not in INSTALL_CHOICES
            or choice.get('swap') != 'none'):
        return ('Invalid partition plan', 'Restart the installer and review the supported partition choices.')
    selection = [libcalamares.globalstorage.value(key) for key in ('neurosAppFirefox', 'neurosAppDolphin')]
    if any(type(value) is not bool for value in selection):
        return ('Invalid application selection', 'Restart the installer and review the application choices before installing.')
    return None
