"""Process restrictions for the trusted offline Linux checker. Never load guest code."""
import ctypes as c
import errno
import os
import resource
import socket
import sys


def confine():
    """Call in a fresh, single-threaded CLI, after imports and before reading stdin."""
    if sys.platform != "linux" or not sys.flags.isolated or not sys.dont_write_bytecode:
        raise RuntimeError("Use Linux and python3 -I -B")
    lib = c.CDLL("libseccomp.so.2")
    lib.seccomp_init.argtypes, lib.seccomp_init.restype = [c.c_uint32], c.c_void_p
    lib.seccomp_syscall_resolve_name.argtypes = [c.c_char_p]
    lib.seccomp_rule_add.argtypes = [c.c_void_p, c.c_uint32, c.c_int, c.c_uint]
    lib.seccomp_load.argtypes = lib.seccomp_release.argtypes = [c.c_void_p]
    lib.seccomp_release.restype = None
    # Freeze locally before a case can be decoded. No path, socket, exec or clone calls.
    os.closerange(3, 2**31 - 1)
    for kind, ceiling in ((resource.RLIMIT_CPU, 3), (resource.RLIMIT_AS, 128 << 20),
                          (resource.RLIMIT_CORE, 0)):
        _, hard = resource.getrlimit(kind)
        cap = ceiling if hard == resource.RLIM_INFINITY else min(hard, ceiling)
        resource.setrlimit(kind, (cap, cap))
    deny = 0x00050000 | errno.EPERM  # SCMP_ACT_ERRNO
    allow = 0x7fff0000  # SCMP_ACT_ALLOW
    ctx = lib.seccomp_init(deny)
    if not ctx:
        raise RuntimeError("filter allocation")
    try:
        calls = (b"read write close brk mmap munmap mremap mprotect madvise futex "
                 b"rt_sigaction rt_sigreturn rt_sigprocmask sigaltstack clock_gettime "
                 b"exit exit_group")
        for name in calls.split():
            number = lib.seccomp_syscall_resolve_name(name)
            if number < 0 or lib.seccomp_rule_add(ctx, allow, number, 0):
                raise RuntimeError("filter rule")
        if lib.seccomp_load(ctx):
            raise RuntimeError("filter load")
    finally:
        lib.seccomp_release(ctx)


def probe():
    """These local operations must each fail before doing useful work."""
    checks = {"open": lambda: open("/dev/null", "rb"), "socket": socket.socket,
              "directory": lambda: os.listdir("."), "pipe": os.pipe}
    for name, operation in checks.items():
        try:
            operation()
        except PermissionError as error:
            if error.errno == errno.EPERM:
                continue
            raise
        raise RuntimeError("unexpectedly allowed " + name)
    return {"denied": list(checks)}


if __name__ == "__main__":
    confine()
    print(probe())
