from __future__ import annotations

from fastmcp.prompts import Message

def regex_password_prompt() -> list[Message]:
    """
    Prompt that tells the password policy to a user

    Returns:
        A list containing one FastMCP message
    """
    return [
        Message(
            {
                "role": "system",
                "content": (
                    "You are a clear, encouraging tutor helping a learner understand "
                    "why their password is either strong or weak. "
                ),
            }
        ),
        Message(
            {
                "role": "user",
                "content": (
                    "You are a clear, encouraging tutor. Read the regex_password_file "
                    "resource and explain each rule of the password to a "
                    "beginner. Use simple language. Keep it to 5 steps max."
                ),
            }
        ),
    ]


def password_check_prompt() -> list[Message]:
    """
    Prompt to check if a password is in the common passwords list

    Returns:
        Conversation template containing FastMCP Message objects.
    """
    return [
        Message(
            {
                "role": "system",
                "content": (
                    "Help the user verify a password using "
                    "the common_passwords tool. Report the password "
                    "strength score and whether the password appears "
                    "in the common passwords list. Do not reveal the "
                    "stored password. Report only if it matches."
                ),
            }
        ),
    ]


PROMPT_DEFINITIONS = [
    {
        "name": "regex_password",
        "description": (
            "Guide a learner through their password and get them understand why their password is either strong or weak."
        ),
        "func": regex_password_prompt,
    },
    {
        "name": "password_check",
        "description": (
            "Check to see if the password is in the common passwords list."
        ),
        "func": password_check_prompt,
    },
]