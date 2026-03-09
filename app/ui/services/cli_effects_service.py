class CliEffectsService:
    def info(self, message: str) -> None:
        print(message)

    def error(self, message: str) -> None:
        print(message)

    def prompt(self, message: str) -> str:
        return input(message)
