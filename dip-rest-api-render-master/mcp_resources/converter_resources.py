"""Reusable MCP resources for the Password Security application."""

from __future__ import annotations

from importlib.resources import path
from typing import Any, Dict


# Check password strength
#1. Take the the string password
#2. check against a regex pattern (10)
#3. Return strong or weak
#Resource: text file of regexs

def regex_password_file() -> Dict[str, Any]:
    """
    Password policy regex resource.

    Returns:
        A dictionary describing the password policy and its regex
    """
    return {
        "id": "regex_password_file",
        "title": "Regex Password File",
        "rules":[
            "At least 10 characters",
            "At least one lowercase letter",
            "At least one uppercase letter",
            "At least one digit",
            "At least one special character",
        ], 
        "notes": [
            "Returns an integer score from 0 to 5, with 5 being the strongest password."
        ]
    }
    
    
def common_password_file() -> str:
    """
    Returns the contents of the common password file

    Returns:
        Either if it is in common passwords list or not.  
    """
    try:
        path = "./common_passwords.txt"
        with open(path, "rt") as file:
            file_contents = file.read()
            return file_contents
    except FileNotFoundError:
        return "Common password file is not found. Please ensure the file exists in the correct path."





# How would we scope this?
RESOURCE_DEFINITIONS = [
    {
        "name": "regex_password_file",
        "description": "A file that is presented in regex that is the policy of the password.",
        "mime_type": "text/plain",
        "func": regex_password_file,
    },
    {
        "name": "common_password_file",
        "description": "Text file of common passwords list, one per line.",
        "mime_type": "text/plain",
        "func": common_password_file,
    },
]
