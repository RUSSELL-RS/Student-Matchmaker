"""Provides LoggingService convenience class for application logging."""

import logging
import logging.handlers
import os

from studentmatchmaker.settings import Settings


class LoggingService():
    """Provides logging services."""

    def __init__(self, class_name: str, logfile_prefix_name: str = None) -> None:
        """Initialize instance."""
        self._logger = logging.getLogger(class_name)
        self._logger.propagate = False
        self._settings_dict = Settings().read_settings_file_from_location()
        self._logfile_prefix_name = logfile_prefix_name
        self.log_level = logging.ERROR

        match self._settings_dict['log_level']:
            case 'notset':
                self.log_level = logging.NOTSET
            case 'debug':
                self.log_level = logging.DEBUG
            case 'info':
                self.log_level = logging.INFO
            case 'warning':
                self.log_level = logging.WARNING
            case 'error':
                self.log_level = logging.ERROR
            case 'critical':
                self.log_level = logging.CRITICAL
            case _:
                self.log_level = logging.ERROR
        self._logger.setLevel(self.log_level)

        self._formatter = \
            logging.Formatter('%(levelname)s:%(name)s:%(asctime)s:%(message)s')

        if not self._logger.handlers:
            if self._settings_dict['log_to_console']:
                self._ch = logging.StreamHandler()
                self._ch.setLevel(logging.DEBUG)
                self._ch.setFormatter(self._formatter)
                self._logger.addHandler(self._ch)

            if self._settings_dict['log_to_file']:
                os.makedirs(self._settings_dict['logs_dir'], exist_ok=True)
                log_file = os.path.join(self._settings_dict['logs_dir'],
                                        f"{self._logfile_prefix_name}_"
                                        f"{self._settings_dict['log_filename']}")
                self._fh = logging.handlers.TimedRotatingFileHandler(
                    log_file, when='midnight', backupCount=20)
                self._fh.setLevel(logging.DEBUG)
                self._fh.setFormatter(self._formatter)
                self._logger.addHandler(self._fh)

    def log_debug(self, message):
        """Log to debug."""
        self._logger.debug(message)

    def log_error(self, message):
        """Log to error."""
        self._logger.error(message)

    def log_info(self, message):
        """Log to info."""
        self._logger.info(message)

    def log_warning(self, message):
        """Log to warning."""
        self._logger.warning(message)

    def log_critical(self, message):
        """Log to critical."""
        self._logger.critical(message)
