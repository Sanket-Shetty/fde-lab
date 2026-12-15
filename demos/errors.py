for text in ["215.00", "abc", ""]:
    try:
        value = float(text)
    except ValueError as err:
        print("could not convert:", repr(text), "->", err)
    else:
        print("ok:", value)
    finally:
        print("  checked", repr(text))
