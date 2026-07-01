# import json

# def load_questions(skill):
#     with open(f"questions/{skill.lower()}.json", "r") as file:
#         data = json.load(file)

#     return data["questions"]
import json
import os


def load_questions(skill):
    """
    Load questions for the selected skill.
    """

    file_path = os.path.join(
        "questions",
        f"{skill.lower()}.json"
    )

    if not os.path.exists(file_path):
        raise FileNotFoundError(f"No question file found for {skill}")

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data["questions"]