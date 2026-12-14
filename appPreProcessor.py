# ##########################################################
# FlatCAM: 2D Post-processing for Manufacturing            #
# http://flatcam.org                                       #
# File Author: Matthieu Berthomé                           #
# Date: 5/26/2017                                          #
# MIT Licence                                              #
# ##########################################################

import importlib.util
import logging
import sys
from abc import ABCMeta, abstractmethod
from contextvars import ContextVar
from pathlib import Path

log = logging.getLogger('base')
# Keep direct legacy imports registered in the module-root dictionary.
# Discovery scopes registration to each file so simultaneous loads cannot
# overwrite each other or retain classes from a module that failed to import.
preprocessors = {}
_registration = ContextVar("preprocessor_registration", default=preprocessors)


class ABCPreProcRegister(ABCMeta):
    # handles preprocessors registration on instantiation
    def __new__(cls, clsname, bases, attrs):
        newclass = super(ABCPreProcRegister, cls).__new__(cls, clsname, bases, attrs)
        if object not in bases:
            registry = _registration.get()
            if newclass.__name__ in registry:
                log.warning('Preprocessor %s has been overridden' % newclass.__name__)
            registry[newclass.__name__] = newclass()  # here is your register function
        return newclass


class PreProc(object, metaclass=ABCPreProcRegister):
    @abstractmethod
    def start_code(self, p):
        pass

    @abstractmethod
    def lift_code(self, p):
        pass

    @abstractmethod
    def down_code(self, p):
        pass

    @abstractmethod
    def toolchange_code(self, p):
        pass

    @abstractmethod
    def up_to_zero_code(self, p):
        pass

    @abstractmethod
    def rapid_code(self, p):
        pass

    @abstractmethod
    def linear_code(self, p):
        pass

    @abstractmethod
    def end_code(self, p):
        pass

    @abstractmethod
    def feedrate_code(self, p):
        pass

    @abstractmethod
    def spindle_code(self, p):
        pass

    @abstractmethod
    def spindle_stop_code(self, p):
        pass


class AppPreProcTools(object, metaclass=ABCPreProcRegister):
    @abstractmethod
    def start_code(self, p):
        pass

    @abstractmethod
    def lift_code(self, p):
        pass

    @abstractmethod
    def down_z_start_code(self, p):
        pass

    @abstractmethod
    def lift_z_dispense_code(self, p):
        pass

    @abstractmethod
    def down_z_stop_code(self, p):
        pass

    @abstractmethod
    def toolchange_code(self, p):
        pass

    @abstractmethod
    def rapid_code(self, p):
        pass

    @abstractmethod
    def linear_code(self, p):
        pass

    @abstractmethod
    def end_code(self, p):
        pass

    @abstractmethod
    def feedrate_xy_code(self, p):
        pass

    @abstractmethod
    def z_feedrate_code(self, p):
        pass

    @abstractmethod
    def feedrate_z_dispense_code(self, p):
        pass

    @abstractmethod
    def spindle_fwd_code(self, p):
        pass

    @abstractmethod
    def spindle_rev_code(self, p):
        pass

    @abstractmethod
    def spindle_off_code(self, p):
        pass

    @abstractmethod
    def dwell_fwd_code(self, p):
        pass

    @abstractmethod
    def dwell_rev_code(self, p):
        pass


def bundled_preprocessors_dir():
    entry = sys.executable if getattr(sys, "frozen", False) else __file__
    return Path(entry).resolve().parent / "preprocessors"


def discover_preprocessors(directories, *, on_error=None):
    """Load each resolved file once, with later directories winning name conflicts."""
    found = {}
    seen = set()
    for directory in directories:
        for path in sorted(Path(directory).glob("*.py")):
            registered = {}
            token = _registration.set(registered)
            try:
                path = path.resolve()
                if path in seen or not path.is_file():
                    continue
                seen.add(path)
                spec = importlib.util.spec_from_file_location("FlatCAMPostProcessor", path)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
            except Exception as exc:
                if on_error is None:
                    raise
                on_error(path, exc)
            else:
                for name, instance in registered.items():
                    # Imported base classes have their own source files. Do not
                    # expose them depending on the state of Python's import cache.
                    if type(instance).__module__ != spec.name:
                        continue
                    if name in found:
                        log.warning("Preprocessor %s has been overridden by %s", name, path)
                    found[name] = instance
            finally:
                _registration.reset(token)
    return found


def load_preprocessors(app, include_user=True):
    directories = [bundled_preprocessors_dir()]
    if include_user:
        directories.insert(0, Path(app.data_path) / "preprocessors")

    def report_error(path, exc):
        app.log.error("Could not load %s: %s", path, exc)
        if hasattr(app, "report_startup_warning"):
            app.report_startup_warning(
                title="Preprocessor could not be loaded: %s" % path.name,
                detail=str(exc),
                suggestion="Review or replace the named preprocessor. Core startup can continue."
            )

    return discover_preprocessors(directories, on_error=report_error)
