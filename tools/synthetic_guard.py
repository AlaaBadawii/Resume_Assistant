"""Trusted synthetic tests on Linux. Python checks only."""
import ipaddress
import os
import sys

roots = {os.environ['RA_ROOT'], os.path.dirname(sys.prefix)}
blocked = tuple(os.path.join(root, p) for root in roots
                for p in ('.env', 'data', 'output', 'src', 'tests', 'main.py', 'templates'))


def check_path(value):
    path = os.path.realpath(os.fsdecode(value))
    if any(path == p or path.startswith(p + os.sep) for p in blocked):
        raise PermissionError('Original project input disabled')


def guard(event, args):
    if event in ('socket.getaddrinfo', 'socket.gethostbyname', 'socket.gethostbyaddr'):
        host = args[0]
    elif event == 'socket.getnameinfo':
        host = args[0][0]
    elif event in ('socket.connect', 'socket.sendto', 'socket.sendmsg', 'socket.bind'):
        if not isinstance(args[1], tuple):
            return  # local domain socket or connected descriptor
        host = args[1][0]
    else:
        if event in ('open', 'os.listdir', 'os.scandir') and isinstance(args[0], (str, bytes)):
            check_path(args[0])
        return
    if host is None or host == 'localhost':
        return
    try:
        if ipaddress.ip_address(host).is_loopback:
            return
    except ValueError:
        pass
    raise PermissionError('External network disabled')


_original_open = os.open


def checked_open(path, flags, mode=0o777, *, dir_fd=None):
    if dir_fd is not None and not os.path.isabs(path):
        check_path(os.path.join(os.readlink(f'/proc/self/fd/{dir_fd}'), os.fsdecode(path)))
    return _original_open(path, flags, mode, dir_fd=dir_fd)


if _original_open in os.supports_dir_fd:
    os.supports_dir_fd.add(checked_open)
os.open = checked_open
sys.addaudithook(guard)
ACTIVE = True
