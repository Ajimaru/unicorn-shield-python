class unicornmock:
    """Stand-in for the unicornshield module when no hardware is attached.

    Used as a class, not an instance (``from src.unicorn_mock import
    unicornmock as unicorn``), so every method is a staticmethod.
    """

    @staticmethod
    def leftEyeOn():
        pass

    @staticmethod
    def leftEyeOff():
        pass

    @staticmethod
    def rightEyeOn():
        pass

    @staticmethod
    def rightEyeOff():
        pass

    @staticmethod
    def nose():
        return 13

    @staticmethod
    def buttonPressed():
        return False

    @staticmethod
    def setPixel(x, r, g, b):
        pass

    @staticmethod
    def show():
        pass
