import actions
from registry import NAMES, dispatch


def main(item):
    print(actions.format_label(item))
    for name in NAMES:
        print(dispatch(name, item))
    print(actions.do_export(item))


if __name__ == "__main__":
    main("report")
