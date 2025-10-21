import os.path
import sys
from magicalimport.compat import _create_module
from magicalimport.compat import import_module as import_module_original


def expose_all_members(module, globals_=None, _depth=2):
    """TODO: Implement this function"""
    import inspect
    
    # If no globals dictionary provided, get caller's globals using stack inspection
    if globals_ is None:
        frame = inspect.currentframe()
        try:
            # Navigate up the stack to get caller's frame
            for _ in range(_depth - 1):
                frame = frame.f_back
                if frame is None:
                    raise RuntimeError("Invalid depth for stack frame inspection")
            globals_ = frame.f_globals
        finally:
            del frame
    
    # Get all attributes from the module
    for name in dir(module):
        # Only expose public members (not starting with underscore)
        if not name.startswith('_'):
            globals_[name] = getattr(module, name)


def expose_members(module, members, globals_=None, _depth=1):
    if globals_ is None:
        frame = sys._getframe(_depth)
        globals_ = frame.f_globals
    globals_.update({k: module.__dict__[k] for k in members})
    return globals_


def import_from_physical_path(path, as_=None, here=None):
    if here is not None:
        here = here if os.path.isdir(here) else os.path.dirname(here)
        here = os.path.normpath(os.path.abspath(here))
        path = os.path.join(here, path)
    module_id = as_ or path.replace("/", "_").rsplit(".py", 1)[0]
    if module_id in sys.modules:
        return sys.modules[module_id]
    try:
        return _create_module(module_id, path)
    except FileNotFoundError as e:
        raise ModuleNotFoundError(e) from None


def import_module(module_path, here=None, sep=":"):
    _, ext = os.path.splitext(module_path)
    if ext == ".py":
        return import_from_physical_path(module_path, here=here)
    else:
        return import_module_original(module_path)


def import_symbol(sym, here=None, sep=":", ns=None, silent=False):
    if ns is not None and sep not in sym:
        sym = "{}{}{}".format(ns, sep, sym)
    module_path, fn_name = sym.rsplit(sep, 2)
    try:
        module = import_module(module_path, here=here, sep=sep)
    except ImportError as e:  # ModuleNotFoundError is subclass of ImportError
        if not silent:
            sys.stderr.write("could not import {!r}\n{}\n".format(sym, e))
        raise
    try:
        return getattr(module, fn_name)
    except AttributeError as e:
        if not silent:
            sys.stderr.write("could not import {!r}\n{}\n".format(sym, e))
        raise ImportError(e) from None
