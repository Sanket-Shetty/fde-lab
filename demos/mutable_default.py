def add_tag_bad(tag, tags=[]):
    tags.append(tag)
    return tags


def add_tag_good(tag, tags=None):
    if tags is None:
        tags = []
    tags.append(tag)
    return tags


print(add_tag_bad("late"))
print(add_tag_bad("damaged"))
print(add_tag_good("late"))
print(add_tag_good("damaged"))
