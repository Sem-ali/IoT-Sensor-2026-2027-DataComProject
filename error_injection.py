
# Error Injection Methods

ERROR_NAMES = {
    "0": "No Error",
    "1": "Character Substitution",
    "2": "Character Insertion",
    "3": "Burst Error"
}


# 1. Character Substitution
def character_substitution(data):
    return data.replace("HUM=65", "HUM=85", 1)


# 2. Character Insertion
def character_insertion(data):
    return data.replace("HUM=65", "HUM=695", 1)


# 3. Burst Error
def burst_error(data):
    return data.replace("28.5", "91.7", 1)


# Apply selected error
def inject_error(data, choice):
    if choice == "0":
        return data

    elif choice == "1":
        return character_substitution(data)

    elif choice == "2":
        return character_insertion(data)

    elif choice == "3":
        return burst_error(data)

    else:
        raise ValueError("Invalid error selection")


# Standalone test
if __name__ == "__main__":
    data = "TEMP=28.5;HUM=65;AIR=42"

    print("Original data:", data)

    for choice in ERROR_NAMES:
        print(
            ERROR_NAMES[choice],
            "->",
            inject_error(data, choice)
        )
