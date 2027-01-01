# -*- coding: utf-8 -*-
# logging_config.py
#
# Standard logging configuration, shared by all scripts.
#
# Copyright (C) 2026-2027 Dominic Ford <https://dcford.org.uk/>
#
# This code is free software; you can redistribute it and/or modify it under
# the terms of the GNU General Public License as published by the Free Software
# Foundation; either version 3 of the License, or (at your option) any later
# version.
#
# You should have received a copy of the GNU General Public License along with
# this file; if not, write to the Free Software Foundation, Inc., 51 Franklin
# Street, Fifth Floor, Boston, MA  02110-1301, USA

# ----------------------------------------------------------------------------

"""
Standard logging configuration, shared by all scripts which use the archive_helpers module.
"""

import logging
import sys

from typing import Final

# Format of each log message, and of the timestamp within it
LOG_FORMAT: Final[str] = '[%(asctime)s] %(levelname)s:%(filename)s:%(message)s'
LOG_DATE_FORMAT: Final[str] = '%d/%m/%Y %H:%M:%S'


def configure_logging(level: int = logging.INFO) -> None:
    """
    Configure the root logger to write messages to stdout, in our standard format.

    Every script should call this when it starts. It should also be the <initializer> of every multiprocessing pool,
    with the parent process's logging level passed in <initargs>, e.g.:

        multiprocessing.Pool(n, initializer=configure_logging, initargs=(logging.getLogger().getEffectiveLevel(),))

    From Python 3.14, child processes on Linux are started with the 'forkserver' method rather than 'fork', so they
    do not inherit the logging configuration of their parent process, and must configure logging themselves when they
    start.

    As with logging.basicConfig, this has no effect if the root logger already has handlers configured.

    :param level:
        The minimum level of the messages to log, e.g. logging.INFO or logging.DEBUG.
    :return:
        None
    """
    logging.basicConfig(level=level,
                        stream=sys.stdout,
                        format=LOG_FORMAT,
                        datefmt=LOG_DATE_FORMAT)
