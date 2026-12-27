from ledbadge import BOLD, COLS, Frame, Message, build, draw_text, text_width


def hello() -> list[Frame]:
    text = "Hello"
    return [draw_text(BOLD, text, x, 1) for x in range(COLS, -text_width(BOLD, text) - 2, -2)]


if __name__ == "__main__":
    build(__file__, [Message(name="hello", frames=hello(), speed=4)])
