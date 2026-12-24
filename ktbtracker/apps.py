from django.apps import AppConfig


class KtbtrackerConfig(AppConfig):
    name = 'ktbtracker'

    def ready(self) -> None:
        # Import signals to ensure they are registered
        import ktbtracker.signals
        