def outer():
    value = 1

    def inner():
        return value + 1

    if value:
        return inner()
    return None


class Greeter:
    def greet(self, name: str) -> str:
        if not name:
            return "hi"
        return f"hello {name}"
