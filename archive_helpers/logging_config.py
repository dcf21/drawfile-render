# -*- coding: utf-8 -*-
# logging_config.py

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
