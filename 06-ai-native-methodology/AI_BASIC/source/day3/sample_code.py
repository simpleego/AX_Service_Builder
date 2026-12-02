import os

API_KEY = "sk-test-1234567890"


def average(scores):
    return sum(scores) / len(scores)


def read_config(path):
    f = open(path)
    return f.read()


def run_command(user_input):
    os.system("echo " + user_input)


def find_user(users, name):
    for u in users:
        if u["name"] == name:
            return u
