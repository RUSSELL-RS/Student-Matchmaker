"""Manage application settings."""

import json


class Settings():
    """Manage application settings."""

    def __init__(self, default_settings_filename: str = 'app_settings.json'):
        """Initialize instance."""
        self._default_settings_filename = default_settings_filename

    def create_settings_json_file(self,
                                  filename: str = 'app_settings.json') -> dict:
        """Create default settings file if none exists."""
        if not isinstance(filename, str):
            filename = self._default_settings_filename

        settings = {
            'logs_dir': 'logs',
            'log_filename': 'app.log',
            'log_level': 'debug',
            'log_to_console': False,
            'log_to_file': True,
            'deployed_to_production': False,
        }
        try:
            with open(filename, 'w') as f:
                f.write(json.dumps(settings, indent=4))
        except Exception as e:
            raise Exception(f'{e}')
        return settings

    def read_settings_file_from_location(self,
                                         filename: str = 'app_settings.json') -> dict:
        """Read settings file and return dictionary.

        If settings file does not exist create default settings file.
        """
        settings = {}
        try:
            with open(filename, 'r') as f:
                settings = json.loads(f.read())
        except Exception:
            settings = self.create_settings_json_file(filename)

        return settings
